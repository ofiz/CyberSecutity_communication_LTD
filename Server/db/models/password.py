from __future__ import annotations
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from sqlmodel import Column, Integer, String, DateTime, Boolean, text
from sqlalchemy import UniqueConstraint

class Password(SQLModel, table=True):
    """
    Password model for storing hashed passwords with HMAC+Salt as per project requirements.
    Includes lockout mechanism and password reset functionality.
    """
    __tablename__ = "passwords"
    __table_args__ = (
        UniqueConstraint("user_id", name="uq_passwords_user_id"),
    )

    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    user_id: int = Field(foreign_key="users.id", nullable=False)

    # Password storage using HMAC-SHA256 + Salt as required
    password_hash: str = Field(sa_column=Column(String(64), nullable=False))    # SHA-256 hex = 64 chars
    password_salt: str = Field(sa_column=Column(String(64), nullable=False))    # 32 bytes hex = 64 chars

    # Account lockout mechanism (3 failed attempts as per requirements)
    failed_logins: int = Field(default=0, sa_column=Column(Integer, default=0))
    last_failed_at: Optional[datetime] = Field(default=None, sa_column=Column(DateTime))
    lockout_until: Optional[datetime] = Field(default=None, sa_column=Column(DateTime))
    is_locked: bool = Field(default=False, sa_column=Column(Boolean, default=False))

    # Password reset tokens (SHA-1 as per project requirements)
    reset_token_sha1: Optional[str] = Field(default=None, sa_column=Column(String(40)))     # SHA-1 hex = 40 chars
    reset_token_expires_at: Optional[datetime] = Field(default=None, sa_column=Column(DateTime))
    reset_token_used: bool = Field(default=False, sa_column=Column(Boolean, default=False))

    # Audit fields
    created_at: datetime = Field(sa_column=Column(DateTime, server_default=text("CURRENT_TIMESTAMP"), nullable=False))
    updated_at: Optional[datetime] = Field(default=None, sa_column=Column(DateTime, onupdate=datetime.utcnow))

    # Relationship
    user: Optional["User"] = Relationship(back_populates="password_data")