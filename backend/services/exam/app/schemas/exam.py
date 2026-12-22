from datetime import datetime
from enum import Enum
from typing import List, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.question import Level, Points, QuestionResponse, QuestionType

Status = Literal["DRAFT", "PUBLISHED", "CLOSED"]


class ExamType(str, Enum):
    RANDOM = "RANDOM"
    FIXED = "FIXED"


class MatrixRule(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    chapter_id: UUID
    level: Level
    question_type: QuestionType
    quantity: int = Field(ge=1, le=200)
    points: Points


def check_window(start: Optional[datetime], end: Optional[datetime]) -> None:
    if start and end:
        if (start.tzinfo is None) != (end.tzinfo is None):
            raise ValueError("start_at và end_at phải cùng kiểu múi giờ")
        if end <= start:
            raise ValueError("end_at phải sau start_at")


class ExamBase(BaseModel):
    subject_id: UUID
    exam_type: ExamType
    exam_name: str = Field(min_length=1, max_length=255)
    access_code: str = Field(min_length=4, max_length=20)
    duration_minutes: int = Field(default=60, ge=1, le=600)
    allow_review_answers: bool = False
    max_attempts: int = Field(default=1, ge=1, le=10)
    start_at: Optional[datetime] = None
    end_at: Optional[datetime] = None


class ExamCreate(ExamBase):
    """Đề mới luôn là DRAFT, client không được tự chọn trạng thái."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    matrix: List[MatrixRule] = Field(default_factory=list)
    question_ids: List[UUID] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_exam(self):
        check_window(self.start_at, self.end_at)
        if self.exam_type == ExamType.RANDOM:
            if not self.matrix or self.question_ids:
                raise ValueError("Đề ngẫu nhiên chỉ dùng matrix")
        elif not self.question_ids or self.matrix:
            raise ValueError("Đề khóa chỉ dùng question_ids")
        if len(set(self.question_ids)) != len(self.question_ids):
            raise ValueError("question_ids bị trùng")
        return self


class ExamUpdate(BaseModel):
    """Router dùng model_dump(exclude_unset=True)."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    exam_name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    access_code: Optional[str] = Field(default=None, min_length=4, max_length=20)
    duration_minutes: Optional[int] = Field(default=None, ge=1, le=600)
    allow_review_answers: Optional[bool] = None
    max_attempts: Optional[int] = Field(default=None, ge=1, le=10)
    start_at: Optional[datetime] = None
    end_at: Optional[datetime] = None
    status_id: Optional[Status] = None

    @model_validator(mode="after")
    def validate_window(self):
        check_window(self.start_at, self.end_at)
        return self


class ExamResponse(ExamBase):
    model_config = ConfigDict(from_attributes=True)

    exam_id: UUID
    owner_id: UUID
    status_id: Status
    created_at: datetime
    updated_at: datetime


class ExamDetailResponse(ExamResponse):
    """Chỉ dành cho giảng viên/admin."""
    matrix: List[MatrixRule] = Field(default_factory=list)
    questions: List[QuestionResponse] = Field(default_factory=list)