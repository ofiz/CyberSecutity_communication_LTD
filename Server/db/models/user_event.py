from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlmodel import SQLModel, Field, Column, String, Integer, DateTime, Text
from sqlalchemy import text
from sqlalchemy import Enum as SAEnum


class UserEventType(str, Enum):
    """
    Allowed event types for auditing user actions.
    Stored as VARCHAR via SQLAlchemy Enum with string values.
    """
    CREATE_USER = "create_user"
    LOGIN = "login"
    DELETE_USER = "delete_user"
    PASSWORD_CHANGE = "password_change"
    PASSWORD_RESET = "password_reset"
    FAILED_LOGIN = "failed_login"
    LOCKOUT = "lockout"
    UNLOCK = "unlock"


class UserEvent(SQLModel, table=True):
    """
    Audit log for user-related events.
    """
    __tablename__ = "user_events"

    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    user_id: int = Field(foreign_key="users.id", nullable=False)

    # Persist enum as VARCHAR (not native DB enum) for portability
    event_type: UserEventType = Field(sa_column=Column(SAEnum(UserEventType), nullable=False))

    description: Optional[str] = Field(default=None, sa_column=Column(Text))
    value: Optional[str] = Field(default=None, sa_column=Column(String(255)))
    ip_address: Optional[str] = Field(default=None, sa_column=Column(String(45)))

    date: datetime = Field(sa_column=Column(DateTime, server_default=text("CURRENT_TIMESTAMP"), nullable=False))