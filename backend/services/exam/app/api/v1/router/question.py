# from typing import List, Dict, Any, Optional
# from uuid import UUID
# from fastapi import APIRouter, Depends, HTTPException, Query, status
# from sqlmodel import Session, select, or_

# from app.api.v1.deps import get_db, get_current_user
# from app.models.question import Question

# router = APIRouter()


# # ===================================================================
# # 1. API LẤY TOÀN BỘ NGÂN HÀNG CÂU HỎI (CÓ LỌC & TÌM KIẾM)
# # ===================================================================
# @router.get("/bank")
# @router.get("/bank/")
# def get_question_bank(
#     type: Optional[str] = Query(default=None),
#     search: Optional[str] = Query(default=None),
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_user),
# ):
#     """Chỉ lấy những câu hỏi gốc thuộc Ngân hàng câu hỏi (exam_id IS NULL)."""
#     conditions = [Question.exam_id == None]

#     user_id_str = current_user.get("user_id") or current_user.get("id")
#     if hasattr(Question, "owner_id") and user_id_str:
#         try:
#             u_uuid = UUID(str(user_id_str))
#             conditions.append(or_(Question.owner_id == u_uuid, Question.owner_id == None))
#         except (ValueError, TypeError):
#             pass

#     if type and type != "ALL":
#         conditions.append(Question.question_type == type)

#     if search and search.strip():
#         conditions.append(Question.content.ilike(f"%{search.strip()}%"))

#     statement = select(Question).where(*conditions)
#     questions = db.exec(statement).all()

#     formatted_questions = []
#     for q in questions:
#         q_data = q.data or {}
#         q_id_str = str(q.question_id)

#         formatted_questions.append({
#             "id": q_id_str,
#             "question_id": q_id_str,
#             "question_type": q.question_type,
#             "type": q.question_type,
#             "content": q.content,
#             "title": q.content,
#             "points": float(q.points) if q.points is not None else 1.0,
#             "data": q_data,
#             "options": q_data.get("options", []),
#             "statements": q_data.get("statements", []),
#             "blanks": q_data.get("blanks", []),
#             "sample_answer": q_data.get("sample_answer", "") or q_data.get("explanation", ""),
#             "explanation": q_data.get("explanation", "") or q_data.get("sample_answer", ""),
#         })

#     return formatted_questions


# # ===================================================================
# # 2. TẠO CÂU HỎI MỚI VÀO NGÂN HÀNG HOẶC ĐỀ THI
# # ===================================================================
# @router.post("")
# @router.post("/")
# def create_bank_question(
#     payload: Dict[str, Any],
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_user),
# ):
#     user_id_str = current_user.get("user_id") or current_user.get("id")
#     owner_id = UUID(str(user_id_str)) if user_id_str else None

#     exam_id_str = payload.get("exam_id")
#     exam_id = UUID(str(exam_id_str)) if exam_id_str else None

#     q_type = payload.get("question_type") or payload.get("type", "single_choice")
#     content = payload.get("content") or payload.get("title", "")
#     points = float(payload.get("points", 1.0))
#     q_data = payload.get("data") or {}

#     new_q = Question(
#         exam_id=exam_id,
#         question_type=q_type,
#         content=content,
#         points=points,
#         data=q_data
#     )

#     if hasattr(new_q, "owner_id") and owner_id:
#         setattr(new_q, "owner_id", owner_id)

#     db.add(new_q)
#     db.commit()
#     db.refresh(new_q)
#     return new_q


# # ===================================================================
# # 3. CẬP NHẬT CÂU HỎI TRONG NGÂN HÀNG
# # ===================================================================
# @router.put("/{question_id}")
# @router.patch("/{question_id}")
# def update_question(
#     question_id: UUID,
#     payload: Dict[str, Any],
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_user),
# ):
#     """Cập nhật nội dung, loại câu hỏi, thang điểm và đáp án của câu hỏi."""
#     question = db.get(Question, question_id)
#     if not question:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Không tìm thấy câu hỏi."
#         )

#     if "question_type" in payload or "type" in payload:
#         question.question_type = payload.get("question_type") or payload.get("type")

#     if "content" in payload or "title" in payload:
#         question.content = payload.get("content") or payload.get("title")

#     if "points" in payload and payload["points"] is not None:
#         question.points = float(payload["points"])

#     if "data" in payload and payload["data"] is not None:
#         question.data = payload["data"]

#     db.add(question)
#     db.commit()
#     db.refresh(question)
#     return question


# # ===================================================================
# # 4. XÓA CÂU HỎI
# # ===================================================================
# @router.delete("/{question_id}")
# def delete_question(
#     question_id: UUID,
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_user),
# ):
#     """Xóa một câu hỏi theo ID."""
#     question = db.get(Question, question_id)
#     if not question:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Không tìm thấy câu hỏi."
#         )

#     db.delete(question)
#     db.commit()
#     return {"message": "Xóa câu hỏi thành công."}


# code mới

from decimal import Decimal
from typing import Dict, Any, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select, or_

from app.api.v1.deps import get_db, get_current_user
from app.models.question import Question

router = APIRouter()


def require_instructor(current_user: dict = Depends(get_current_user)) -> dict:
    role = str(current_user.get("role") or current_user.get("user_role") or "").upper()
    if role not in ("INSTRUCTOR", "TEACHER", "ADMIN"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chỉ giảng viên hoặc quản trị viên mới có quyền truy cập ngân hàng câu hỏi!",
        )
    return current_user


def _get_user_id(current_user: dict) -> str:
    return str(current_user.get("user_id") or current_user.get("id") or current_user.get("sub") or "")


def _check_question_owner(question: Question, current_user: dict) -> None:
    role = str(current_user.get("role") or current_user.get("user_role") or "").upper()
    if role == "ADMIN":
        return
    if question.owner_id and str(question.owner_id) != _get_user_id(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền sửa hoặc xóa câu hỏi của người khác!",
        )


@router.get("/bank")
@router.get("/bank/")
def get_question_bank(
    type: Optional[str] = Query(default=None),
    chapter_id: Optional[UUID] = Query(default=None),
    level: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_instructor),
):
    conditions = [Question.exam_id == None]

    role = str(current_user.get("role") or current_user.get("user_role") or "").upper()
    user_id_str = _get_user_id(current_user)
    if role != "ADMIN" and user_id_str:
        try:
            u_uuid = UUID(user_id_str)
            conditions.append(or_(Question.owner_id == u_uuid, Question.owner_id == None))
        except (ValueError, TypeError):
            pass

    if type and type.upper() != "ALL":
        conditions.append(Question.question_type == type.lower())
    if chapter_id:
        conditions.append(Question.chapter_id == chapter_id)
    if level and level.upper() != "ALL":
        conditions.append(Question.level == level.lower())
    if search and search.strip():
        conditions.append(Question.content.ilike(f"%{search.strip()}%"))

    questions = db.exec(select(Question).where(*conditions).order_by(Question.created_at.desc())).all()

    formatted_questions = []
    for q in questions:
        q_data = q.data or {}
        q_id_str = str(q.question_id)
        pts = float(q.default_points) if q.default_points is not None else 1.0

        formatted_questions.append({
            "id": q_id_str,
            "question_id": q_id_str,
            "chapter_id": str(q.chapter_id) if q.chapter_id else None,
            "level": q.level,
            "question_type": q.question_type,
            "type": q.question_type,
            "content": q.content,
            "title": q.content,
            "points": pts,
            "default_points": pts,
            "data": q_data,
            "options": q_data.get("options", []),
            "statements": q_data.get("statements", []),
            "blanks": q_data.get("blanks", []),
            "sample_answer": q_data.get("sample_answer", "") or q_data.get("explanation", ""),
            "explanation": q_data.get("explanation", "") or q_data.get("sample_answer", ""),
        })

    return formatted_questions


@router.post("")
@router.post("/")
def create_bank_question(
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_instructor),
):
    owner_id = UUID(_get_user_id(current_user))

    chapter_id_raw = payload.get("chapter_id")
    chapter_id = UUID(str(chapter_id_raw)) if chapter_id_raw else None

    raw_pts = payload.get("default_points") if payload.get("default_points") is not None else payload.get("points", 1.0)
    new_q = Question(
        owner_id=owner_id,
        chapter_id=chapter_id,
        level=str(payload.get("level", "medium")).lower(),
        question_type=str(payload.get("question_type") or payload.get("type", "single_choice")).lower(),
        content=str(payload.get("content") or payload.get("title", "")),
        default_points=Decimal(str(raw_pts)),
        data=payload.get("data") or {},
    )

    db.add(new_q)
    db.commit()
    db.refresh(new_q)
    return new_q


@router.put("/{question_id}")
@router.patch("/{question_id}")
def update_question(
    question_id: UUID,
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_instructor),
):
    question = db.get(Question, question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Không tìm thấy câu hỏi.")

    _check_question_owner(question, current_user)

    if "question_type" in payload or "type" in payload:
        question.question_type = str(payload.get("question_type") or payload.get("type")).lower()
    if "content" in payload or "title" in payload:
        question.content = payload.get("content") or payload.get("title")
    if "chapter_id" in payload:
        question.chapter_id = UUID(str(payload["chapter_id"])) if payload["chapter_id"] else None
    if "level" in payload and payload["level"]:
        question.level = str(payload["level"]).lower()
    if "default_points" in payload or "points" in payload:
        raw_pts = payload.get("default_points") if payload.get("default_points") is not None else payload.get("points")
        if raw_pts is not None:
            question.default_points = Decimal(str(raw_pts))
    if "data" in payload and payload["data"] is not None:
        question.data = payload["data"]

    db.add(question)
    db.commit()
    db.refresh(question)
    return question


@router.delete("/{question_id}")
def delete_question(
    question_id: UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_instructor),
):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Không tìm thấy câu hỏi.")

    _check_question_owner(q, current_user)

    try:
        db.delete(q)
        db.commit()
        return {"status": "success", "message": "Đã xóa câu hỏi thành công."}
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Không thể xóa câu hỏi này vì đang được sử dụng trong đề thi hoặc bài làm của sinh viên. Vui lòng gỡ khỏi đề thi trước khi xóa!",
        )