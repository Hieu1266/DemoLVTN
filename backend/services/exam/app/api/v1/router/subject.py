from typing import List, Dict, Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.api.v1.deps import get_db, get_current_user
from app.models.subject import Subject, Chapter

router = APIRouter()


def require_instructor(current_user: dict = Depends(get_current_user)) -> dict:
    role = str(current_user.get("role") or current_user.get("user_role") or "").upper()
    if role not in ("INSTRUCTOR", "TEACHER", "ADMIN"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chỉ giảng viên hoặc quản trị viên mới có quyền thực hiện thao tác này!",
        )
    return current_user


@router.get("", response_model=List[Subject])
@router.get("/", response_model=List[Subject])
def list_subjects(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return db.exec(select(Subject).order_by(Subject.created_at.desc())).all()


@router.post("", response_model=Subject, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=Subject, status_code=status.HTTP_201_CREATED)
def create_subject(
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_instructor),
):
    code = str(payload.get("code", "")).strip().upper()
    name = str(payload.get("name", "")).strip()
    if not code or not name:
        raise HTTPException(status_code=400, detail="Mã môn học và tên môn học không được để trống.")

    existing = db.exec(select(Subject).where(Subject.code == code)).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Mã môn học '{code}' đã tồn tại.")

    sub = Subject(code=code, name=name, description=payload.get("description"))
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub


@router.delete("/{subject_id}")
def delete_subject(
    subject_id: UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_instructor),
):
    sub = db.get(Subject, subject_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Không tìm thấy môn học.")
    db.delete(sub)
    db.commit()
    return {"message": "Đã xóa môn học."}


@router.get("/{subject_id}/chapters", response_model=List[Chapter])
def list_chapters(
    subject_id: UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return db.exec(
        select(Chapter)
        .where(Chapter.subject_id == subject_id)
        .order_by(Chapter.order_no.asc())
    ).all()


@router.post("/{subject_id}/chapters", response_model=Chapter, status_code=status.HTTP_201_CREATED)
def create_chapter(
    subject_id: UUID,
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_instructor),
):
    sub = db.get(Subject, subject_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Không tìm thấy môn học.")

    name = str(payload.get("name", "")).strip()
    if not name:
        raise HTTPException(status_code=400, detail="Tên chương không được để trống.")

    order_no = int(payload.get("order_no", 1))
    chap = Chapter(subject_id=subject_id, name=name, order_no=order_no)
    db.add(chap)
    db.commit()
    db.refresh(chap)
    return chap