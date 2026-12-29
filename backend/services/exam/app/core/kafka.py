"""Gui bai nop vao Kafka. SUBMIT_MODE=sync (mac dinh) thi khong dung toi."""
import json
import os
import threading
from datetime import datetime, timezone

SUBMIT_MODE = os.getenv("SUBMIT_MODE", "sync")
BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "kafka:9092")
TOPIC = "exam-submit"
DLQ_TOPIC = "exam-submit-dlq"
PENDING_TTL = 86400

_producer = None
_lock = threading.Lock()


def pending_key(attempt_id) -> str:
    return f"exam:pending:{attempt_id}"


def _get_producer():
    global _producer
    with _lock:
        if _producer is None:
            from confluent_kafka import Producer

            _producer = Producer({
                "bootstrap.servers": BOOTSTRAP,
                "acks": "all",
                "enable.idempotence": True,
                "linger.ms": 5,
                "message.timeout.ms": 5000,
            })
            threading.Thread(target=_poll_forever, args=(_producer,), daemon=True).start()
    return _producer


def _poll_forever(producer):
    while True:
        producer.poll(0.1)


def send(topic: str, key: str, value: bytes) -> None:
    """Chi return khi broker da xac nhan, loi thi raise."""
    done = threading.Event()
    result = {}

    def on_delivery(err, _msg):
        result["err"] = err
        done.set()

    _get_producer().produce(topic, key=key, value=value, on_delivery=on_delivery)
    if not done.wait(6) or result["err"] is not None:
        raise RuntimeError(f"Kafka khong xac nhan: {result.get('err', 'timeout')}")


def publish_submit(attempt_id, answers) -> None:
    message = {
        "attempt_id": str(attempt_id),
        "answers": answers,
        "accepted_at": datetime.now(timezone.utc).isoformat(),
    }
    send(TOPIC, str(attempt_id), json.dumps(message).encode())