from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4
from sqlmodel import Field, SQLModel


class PasswordReset(SQLModel, table=True):
    __tablename__ = "password_reset"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.user_id", index=True)  # Đổi tên bảng nếu User.__tablename__ khác "user"
    otp_hash: Optional[str] = Field(default=None, nullable=True)
    reset_token_hash: Optional[str] = Field(default=None, nullable=True, index=True)
    expires_at: datetime
    is_used: bool = Field(default=False)
    attempts: int = Field(default=0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))