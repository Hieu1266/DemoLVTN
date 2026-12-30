"""Cache de GOC (chua xao) cua de co dinh. Chi dung o server, khong tra thang cho client."""
import json
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID

VERSION_KEY = "exam:paper:ver"
TTL = 600


def _redis():
    from app.api.v1.deps import redis_client
    return redis_client


def get_paper(exam_id, load):
    """load() tra ve [(Question, points)]. Redis loi thi doc thang Postgres."""
    key = None
    try:
        r = _redis()
        key = f"exam:paper:{r.get(VERSION_KEY) or 0}:{exam_id}"
        raw = r.get(key)
        if raw:
            return [
                (SimpleNamespace(question_id=UUID(i["id"]), question_type=i["type"],
                                 content=i["content"], data=i["data"]), Decimal(i["points"]))
                for i in json.loads(raw)
            ]
    except Exception:
        key = None
    pairs = [(q, pts) for q, pts in load()]
    if key and pairs:
        try:
            _redis().set(key, json.dumps([
                {"id": str(q.question_id), "type": q.question_type, "content": q.content,
                 "data": q.data, "points": str(pts)}
                for q, pts in pairs
            ], ensure_ascii=False), ex=TTL)
        except Exception:
            pass
    return pairs


def invalidate():
    """De hoac cau hoi vua sua: doi version, moi cache cu bi bo."""
    try:
        _redis().incr(VERSION_KEY)
    except Exception:
        pass