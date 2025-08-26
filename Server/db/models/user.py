from __future__ import annotations
from datetime import datetime
from typing import List, Optional
from sqlmodel import SQLModel, Field, Relationship, DateTime, Column, String, Boolean

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    username: str = Field(sa_column=Column(String(50), unique=True, index=True, nullable=False))
    email: str = Field(sa_column=Column(String(191), unique=True, index=True, nullable=False))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login_at: Optional[datetime] = None

    # Reset token tracking per project requirement (SHA-1 hex length=40)
    reset_token_sha1: Optional[str] = Field(default=None, sa_column=Column(String(40)))
    reset_token_expires_at: Optional[datetime] = Field(default=None, sa_column=Column(DateTime))
    reset_token_used: bool = Field(default=False, sa_column=Column(Boolean, default=False))

    password_data: Optional["Password"] = Relationship(back_populates="user", sa_relationship_kwargs={"uselist": False})
    user_events: List["UserEvent"] = Relationship(back_populates="user")