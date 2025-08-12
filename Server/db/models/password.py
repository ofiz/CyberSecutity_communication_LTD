from __future__ import annotations
from datetime import datetime, UTC
from typing import List, Optional
from sqlmodel import SQLModel, Field, Relationship
from sqlmodel import Column, Integer, String, DateTime, Boolean, UniqueConstraint
from sqlmodel.dialects.mysql import JSON

class Password(SQLModel, table=True):
    __tablename__ = "passwords"
    __table_args__ = (
        UniqueConstraint("user_id", name="uq_passwords_user_id"),
    )

    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    user_id: int = Field(foreign_key="users.id")

    password_hash: str = Field(sa_column=Column(String(255), nullable=False))
    password_salt: str = Field(sa_column=Column(String(255), nullable=False))

    # Reset token tracking per project requirement (SHA-1 hex length=40)
    reset_token_sha1: Optional[str] = Field(default=None, sa_column=Column(String(40)))
    reset_token_expires_at: Optional[datetime] = Field(default=None, sa_column=Column(DateTime))
    reset_token_used: bool = Field(default=False, sa_column=Column(Boolean, default=False))

    # Lockout / rate limiting
    failed_logins: int = Field(default=0, sa_column=Column(Integer, default=0))
    last_failed_at: Optional[datetime] = Field(default=None, sa_column=Column(DateTime))
    lockout_until: Optional[datetime] = Field(default=None, sa_column=Column(DateTime))
    is_locked: bool = Field(default=False, sa_column=Column(Boolean, default=False))

    created_at: datetime = Field(sa_column=Column(DateTime, server_default=text("CURRENT_TIMESTAMP"), nullable=False))

    user: Optional["User"] = Relationship(back_populates="password_data")