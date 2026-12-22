from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.question import QuestionType

# Field của data được phép gửi cho sinh viên (whitelist)
SAFE_FIELDS = {
    "options": ("id", "text"),
    "statements": ("id", "text"),
    "blanks": ("id", "type", "options"),
}


class JoinExamRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    access_code: str = Field(min_length=4, max_length=20)


class SubmitAttemptRequest(BaseModel):
    """answers: { question_id: câu trả lời }"""
    model_config = ConfigDict(extra="forbid")

    answers: Dict[str, Any] = Field(default_factory=dict, max_length=500)


class StudentQuestionView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    question_id: UUID
    question_type: QuestionType
    content: str
    data: Optional[Dict[str, Any]] = None
    points: Decimal

    @field_validator("data", mode="before")
    @classmethod
    def hide_answers(cls, data):
        if not data:
            return data
        safe = {
            key: [{f: item[f] for f in fields if f in item} for item in data[key]]
            for key, fields in SAFE_FIELDS.items() if key in data
        }
        if "mode" in data:
            safe["mode"] = data["mode"]
        return safe


class AttemptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    attempt_id: UUID
    exam_id: UUID
    user_id: UUID
    total_score: Optional[Decimal] = None
    status: Literal["IN_PROGRESS", "COMPLETED", "NEEDS_GRADING"]
    started_at: datetime
    deadline_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None


class JoinExamResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    attempt_id: UUID
    exam_name: str
    duration_minutes: int
    allow_review_answers: bool = False
    started_at: datetime
    deadline_at: datetime
    saved_answers: Dict[str, Any] = Field(default_factory=dict)
    questions: List[StudentQuestionView] = Field(default_factory=list)