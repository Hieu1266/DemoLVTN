from typing import Optional
from uuid import UUID
import uuid
from datetime import datetime, timezone

from sqlalchemy import UniqueConstraint
from sqlmodel import SQLModel, Field


class Subject(SQLModel, table=True):
    __tablename__ = "subject"

    subject_id: UUID = Field(primary_key=True, index=True, default_factory=uuid.uuid4)
    code: str = Field(unique=True, nullable=False, max_length=30, index=True)
    name: str = Field(nullable=False, max_length=255)
    description: Optional[str] = Field(default=None, nullable=True)
    created_at: datetime = Field(nullable=False, default_factory=lambda: datetime.now(timezone.utc))


class Chapter(SQLModel, table=True):
    __tablename__ = "chapter"
    __table_args__ = (
        UniqueConstraint("subject_id", "order_no", name="uq_subject_chapter_order"),
    )

    chapter_id: UUID = Field(primary_key=True, index=True, default_factory=uuid.uuid4)
    subject_id: UUID = Field(foreign_key="subject.subject_id", nullable=False, index=True)
    name: str = Field(nullable=False, max_length=255)
    order_no: int = Field(nullable=False, default=1)