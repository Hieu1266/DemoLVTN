"""Consumer cham bai: python -m app.worker"""
import json
import logging
import signal
import time
from datetime import datetime
from uuid import UUID

from confluent_kafka import Consumer, TopicPartition
from sqlalchemy.exc import OperationalError
from sqlmodel import Session, select

from app.api.v1.deps import redis_client
from app.core import kafka
from app.core.database import engine
from app.crud.crud_attempt import crud_attempt
from app.models.attempt import Attempt
from app.schemas.attempt import SubmitAttemptRequest

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("worker")
MAX_TRIES = 5
running = True


def stop(*_):
    global running
    running = False


def clear_redis(attempt_id):
    try:
        redis_client.delete(kafka.pending_key(attempt_id), f"exam:draft:{attempt_id}")
    except Exception:
        log.warning("Khong xoa duoc key Redis cua %s", attempt_id)


def handle(raw: bytes):
    """Chay lai nhieu lan van dung: chi cham khi bai con IN_PROGRESS."""
    data = json.loads(raw)
    attempt_id = UUID(data["attempt_id"])
    with Session(engine, expire_on_commit=False) as db:
        attempt = db.exec(
            select(Attempt).where(Attempt.attempt_id == attempt_id).with_for_update()
        ).first()
        if attempt and attempt.status == "IN_PROGRESS":
            result = crud_attempt.process_submit(
                db, attempt=attempt, submit_data=SubmitAttemptRequest(answers=data["answers"])
            )
            # Gio nop tinh theo luc API nhan, khong theo luc cham
            result.submitted_at = datetime.fromisoformat(data["accepted_at"])
            db.add(result)
            db.commit()
    clear_redis(attempt_id)


def main():
    signal.signal(signal.SIGTERM, stop)
    consumer = Consumer({
        "bootstrap.servers": kafka.BOOTSTRAP,
        "group.id": "exam-grader",
        "enable.auto.commit": False,
        "auto.offset.reset": "earliest",
    })
    consumer.subscribe([kafka.TOPIC])
    tries = {}
    while running:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            log.warning("Kafka: %s", msg.error())
            continue
        pos = (msg.partition(), msg.offset())
        try:
            try:
                handle(msg.value())
            except OperationalError:
                raise  # DB tam loi: thu lai mai, khong bo bai
            except Exception:
                tries[pos] = tries.get(pos, 0) + 1
                if tries[pos] < MAX_TRIES:
                    raise
                log.exception("Chuyen sang DLQ: %s", msg.key())
                kafka.send(kafka.DLQ_TOPIC, msg.key(), msg.value())
                clear_pending = msg.key().decode()
                redis_client.delete(kafka.pending_key(clear_pending))
            consumer.commit(message=msg, asynchronous=False)
            tries.pop(pos, None)
        except Exception:
            log.exception("Loi, thu lai %s", pos)
            time.sleep(2)
            try:
                consumer.seek(TopicPartition(msg.topic(), msg.partition(), msg.offset()))
            except Exception:
                log.warning("Partition da chuyen sang worker khac")
    consumer.close()


if __name__ == "__main__":
    main()