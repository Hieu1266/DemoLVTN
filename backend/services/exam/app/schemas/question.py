from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Annotated, Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class QuestionType(str, Enum):
    SINGLE_CHOICE = "single_choice"
    MULTIPLE_SELECT = "multiple_select"
    TRUE_FALSE = "true_false"
    ESSAY = "essay"
    FILL_BLANK = "fill_blank"


class Level(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


Points = Annotated[Decimal, Field(gt=0, max_digits=6, decimal_places=2)]


def check_data(question_type: QuestionType, data: Optional[Dict[str, Any]]) -> None:
    """Chặn câu hỏi thiếu đáp án ngay từ lúc tạo."""
    data = data or {}
    if question_type in (QuestionType.SINGLE_CHOICE, QuestionType.MULTIPLE_SELECT):
        options = data.get("options") or []
        correct = sum(bool(o.get("isCorrect")) for o in options)
        if len(options) < 2 or correct < 1:
            raise ValueError("Cần ít nhất 2 lựa chọn và 1 đáp án đúng")
        if question_type == QuestionType.SINGLE_CHOICE and correct != 1:
            raise ValueError("Câu một đáp án chỉ được có 1 đáp án đúng")
    elif question_type == QuestionType.TRUE_FALSE and not data.get("statements"):
        raise ValueError("Câu đúng/sai cần có statements")
    elif question_type == QuestionType.FILL_BLANK:
        blanks = data.get("blanks") or []
        if not blanks or any(not (b.get("correctAnswer") or b.get("correctAnswers")) for b in blanks):
            raise ValueError("Mỗi chỗ trống cần có đáp án")


class QuestionBase(BaseModel):
    chapter_id: UUID
    level: Level = Level.MEDIUM
    question_type: QuestionType = QuestionType.SINGLE_CHOICE
    content: str = Field(min_length=1)
    data: Optional[Dict[str, Any]] = None
    default_points: Points = Decimal("1.00")


class QuestionCreate(QuestionBase):
    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_data(self):
        check_data(self.question_type, self.data)
        return self


class QuestionUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chapter_id: Optional[UUID] = None
    level: Optional[Level] = None
    question_type: Optional[QuestionType] = None
    content: Optional[str] = Field(default=None, min_length=1)
    data: Optional[Dict[str, Any]] = None
    default_points: Optional[Points] = None

    @model_validator(mode="after")
    def validate_data(self):
        if (self.question_type is None) != (self.data is None):
            raise ValueError("Sửa question_type hoặc data thì phải gửi cả hai")
        if self.question_type:
            check_data(self.question_type, self.data)
        return self


class QuestionResponse(QuestionBase):
    """Chỉ dành cho giảng viên/admin: có đáp án."""
    model_config = ConfigDict(from_attributes=True)

    question_id: UUID
    owner_id: UUID
    created_at: datetime
    updated_at: datetime