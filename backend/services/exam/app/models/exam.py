# from typing import Optional
# from uuid import UUID
# import uuid
# from datetime import datetime, timezone

# from sqlmodel import SQLModel, Field

# from app.models.status_catalog import ExamStatus


# class Exam(SQLModel, table=True):
#     __tablename__ = "exam"

#     exam_id: UUID = Field(primary_key=True, index=True, default_factory=uuid.uuid4)
#     owner_id: UUID = Field(nullable=False, index=True)
#     exam_name: str = Field(nullable=False, max_length=255)
#     access_code: str = Field(unique=True, nullable=False, max_length=20, index=True)
#     duration_minutes: int = Field(nullable=False)
#     allow_review_answers: bool = Field(nullable=False, default=False)
    
#     # ➕ THÊM TRƯỜNG NÀY: NULL hoặc -1 là không giới hạn, >0 là số lần tối đa
#     max_attempts: Optional[int] = Field(default=None, nullable=True) 

#     start_at: Optional[datetime] = Field(default=None, nullable=True)
#     end_at: Optional[datetime] = Field(default=None, nullable=True)
#     created_at: datetime = Field(nullable=False, default_factory=lambda: datetime.now(timezone.utc))
#     updated_at: datetime = Field(nullable=False, default_factory=lambda: datetime.now(timezone.utc))
#     status_id: str = Field(
#         foreign_key="status_catalog.status_id",
#         nullable=False,
#         default=ExamStatus.DRAFT.value,
#     )


# code mới



from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


class ExamType(str, Enum):
    FIXED = "FIXED"
    RANDOM = "RANDOM"


class Exam(SQLModel, table=True):
    __tablename__ = "exam"

    exam_id: UUID = Field(default_factory=uuid4, primary_key=True, index=True)
    owner_id: UUID = Field(index=True)
    subject_id: Optional[UUID] = Field(default=None, foreign_key="subject.subject_id", nullable=True)

    exam_type: str = Field(default=ExamType.FIXED.value)
    exam_name: str = Field(index=True)
    access_code: str = Field(unique=True, index=True)
    duration_minutes: int = Field(default=60)
    allow_review_answers: bool = Field(default=False)

    # Quy ước: None hoặc <= 0 = KHÔNG GIỚI HẠN số lần thi
    max_attempts: Optional[int] = Field(default=None, nullable=True)

    start_at: Optional[datetime] = Field(default=None, nullable=True)
    end_at: Optional[datetime] = Field(default=None, nullable=True)
    status_id: str = Field(default="DRAFT")

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ExamMatrix(SQLModel, table=True):
    __tablename__ = "exam_matrix"

    matrix_id: UUID = Field(default_factory=uuid4, primary_key=True)
    exam_id: UUID = Field(foreign_key="exam.exam_id", index=True)
    chapter_id: Optional[UUID] = Field(default=None, foreign_key="chapter.chapter_id", nullable=True)
    level: str = Field(default="medium")
    question_type: str = Field(default="single_choice")
    quantity: int = Field(default=1)
    points: Decimal = Field(default=Decimal("1.00"))


class ExamQuestion(SQLModel, table=True):
    __tablename__ = "exam_question"

    exam_id: UUID = Field(foreign_key="exam.exam_id", primary_key=True)
    question_id: UUID = Field(foreign_key="question.question_id", primary_key=True)
    order_no: int = Field(default=1)
    points: Decimal = Field(default=Decimal("1.00"))