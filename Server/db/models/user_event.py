from __future__ import annotations
from datetime import datetime, UTC
from enum import Enum
from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from sqlmodel import Column, String, Integer, DateTime, Text, Enum as SAEnum
from sqlalchemy import text

class UserEventType(str, Enum):
    CREATE_USER = "create_user"
    LOGIN = "login"
    DELETE_USER = "delete_user"
    PASSWORD_CHANGE = "password_change"
    PASSWORD_RESET = "password_reset"
    FAILED_LOGIN = "failed_login"
    LOCKOUT = "lockout"
    UNLOCK = "unlock"

class UserEvent(SQLModel, table=True):
    __tablename__ = "user_events"

    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    user_id: int = Field(foreign_key="users.id")
    event_type: UserEventType = Field(sa_column=Column(SAEnum(UserEventType), nullable=False))
    description: Optional[str] = Field(default=None, sa_column=Column(Text))
    value: Optional[str] = Field(default=None, sa_column=Column(String(255)))
    ip_address: Optional[str] = Field(default=None, sa_column=Column(String(45)))
    date: datetime = Field(sa_column=Column(DateTime, server_default=text("CURRENT_TIMESTAMP"), nullable=False))

    user: "User" = Relationship(back_populates="user_events")