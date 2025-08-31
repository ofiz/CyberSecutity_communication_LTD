from datetime import datetime, timedelta
import re
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from pydantic import BaseModel, EmailStr, field_validator
from sqlmodel import Session, select

from ..core.security import (
    hash_password,
    verify_password,
    generate_reset_token,
    sanitize_input,
    is_account_locked,
    handle_failed_login,
    handle_successful_login,
)
from ..core.password_validator import (
    setup_password_validation,
    validate_password,
    get_password_config,
)
from ..core.email_service import email_service
from ..db.session import get_session
from ..db.models.user import User
from ..db.models.password import Password
from ..db.models.user_event import UserEvent, UserEventType

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

setup_password_validation()


class RegisterIn(BaseModel):
    username: str
    email: EmailStr
    password: str

    @field_validator("username")
    @classmethod
    def _sanitize_username(cls, v: str) -> str:
        v = sanitize_input(v)
        if len(v) < 3 or len(v) > 50:
            raise ValueError("Username must be between 3-50 characters")
        return v

    @field_validator("email")
    @classmethod
    def _normalize_email(cls, v: EmailStr) -> str:
        return str(v).lower().strip()

    @field_validator("password")
    @classmethod
    def _check_password_strength(cls, v: str) -> str:
        if not validate_password(v):
            raise ValueError("Password does not meet complexity requirements")
        return v


class LoginIn(BaseModel):
    username: str
    password: str

    @field_validator("username")
    @classmethod
    def _sanitize_username(cls, v: str) -> str:
        return sanitize_input(v)


class ChangePasswordIn(BaseModel):
    username: str
    current_password: str
    new_password: str

    @field_validator("username")
    @classmethod
    def _sanitize_username(cls, v: str) -> str:
        return sanitize_input(v)

    @field_validator("new_password")
    @classmethod
    def _check_password_strength(cls, v: str) -> str:
        if not validate_password(v):
            raise ValueError("Password does not meet complexity requirements")
        return v


class ForgotPasswordIn(BaseModel):
    email: EmailStr

    @field_validator("email")
    @classmethod
    def _normalize_email(cls, v: EmailStr) -> str:
        return str(v).lower().strip()


class ResetPasswordIn(BaseModel):
    email: EmailStr
    token: str
    new_password: str

    @field_validator("email")
    @classmethod
    def _normalize_email(cls, v: EmailStr) -> str:
        return str(v).lower().strip()

    @field_validator("token")
    @classmethod
    def _check_token_format(cls, v: str) -> str:
        if not re.match(r"^[a-f0-9]{40}$", v):
            raise ValueError("Invalid token format")
        return v

    @field_validator("new_password")
    @classmethod
    def _check_password_strength(cls, v: str) -> str:
        if not validate_password(v):
            raise ValueError("Password does not meet complexity requirements")
        return v


@router.post("/register")
def register(data: RegisterIn, background_tasks: BackgroundTasks, db: Session = Depends(get_session)):
    if db.exec(select(User).where(User.username == data.username)).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    if db.exec(select(User).where(User.email == data.email)).first():
        raise HTTPException(status_code=400, detail="Email already exists")

    user = User(username=data.username, email=data.email)
    db.add(user)
    db.commit()
    db.refresh(user)

    digest, salt_hex = hash_password(data.password)
    passwd = Password(user_id=user.id, password_hash=digest, password_salt=salt_hex)
    db.add(passwd)
    db.add(UserEvent(user_id=user.id, event_type=UserEventType.CREATE_USER, description="User registered"))
    db.commit()

    background_tasks.add_task(email_service.send_welcome_email, user.email, user.username)

    return {"id": user.id, "username": user.username, "email": user.email}


@router.post("/login")
def login(data: LoginIn, request: Request, db: Session = Depends(get_session)):
    ip = request.client.host if request.client else None

    user = db.exec(select(User).where(User.username == data.username)).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    pwd = db.exec(select(Password).where(Password.user_id == user.id)).first()
    if not pwd:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if is_account_locked(pwd):
        db.add(UserEvent(user_id=user.id, event_type=UserEventType.LOCKOUT, description="Attempt on locked account",
                         ip_address=ip))
        db.commit()
        raise HTTPException(status_code=423,
                            detail="Account is temporarily locked due to multiple failed login attempts")

    if verify_password(data.password, pwd.password_hash, pwd.password_salt):
        handle_successful_login(pwd, user, db, ip=ip)
        return {"message": "Login successful", "username": user.username}

    cfg = get_password_config()
    max_attempts = cfg["password_requirements"].get("max_login_attempts", 3)
    lockout_minutes = cfg["password_requirements"].get("lockout_duration_minutes", 15)
    handle_failed_login(pwd, max_attempts, lockout_minutes, db, user=user, ip=ip)
    raise HTTPException(status_code=401, detail="Invalid credentials")


@router.post("/change-password")
def change_password(data: ChangePasswordIn, db: Session = Depends(get_session)):
    user = db.exec(select(User).where(User.username == data.username)).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    pwd = db.exec(select(Password).where(Password.user_id == user.id)).first()
    if not pwd:
        raise HTTPException(status_code=404, detail="Password not found")

    if not verify_password(data.current_password, pwd.password_hash, pwd.password_salt):
        db.add(UserEvent(user_id=user.id, event_type=UserEventType.FAILED_LOGIN, description="Wrong current password"))
        db.commit()
        raise HTTPException(status_code=401, detail="Current password is incorrect")

    cfg = get_password_config()
    history_n = cfg["password_requirements"].get("history_count", 3)

    recent = db.exec(
        select(Password).where(Password.user_id == user.id).order_by(Password.created_at.desc()).limit(history_n)
    ).all()

    for old in recent:
        if verify_password(data.new_password, old.password_hash, old.password_salt):
            raise HTTPException(status_code=400, detail=f"Cannot reuse one of your last {history_n} passwords")

    new_digest, new_salt = hash_password(data.new_password)

    pwd.password_hash = new_digest
    pwd.password_salt = new_salt
    pwd.updated_at = datetime.utcnow()

    db.add(UserEvent(user_id=user.id, event_type=UserEventType.PASSWORD_CHANGE, description="Password changed"))
    db.commit()

    return {"detail": "Password changed successfully"}


@router.post("/forgot-password")
def forgot_password(data: ForgotPasswordIn, background_tasks: BackgroundTasks, db: Session = Depends(get_session)):
    user = db.exec(select(User).where(User.email == data.email)).first()
    if not user:
        return {"detail": "If the email exists, a password reset token has been sent"}

    token = generate_reset_token()
    user.reset_token_sha1 = token
    user.reset_token_expires_at = datetime.utcnow() + timedelta(minutes=15)
    user.reset_token_used = False
    db.add(user)
    db.add(UserEvent(user_id=user.id, event_type=UserEventType.PASSWORD_RESET, description="Reset token generated"))
    db.commit()

    background_tasks.add_task(email_service.send_password_reset_email, user.email, token)
    return {"detail": "If the email exists, a password reset token has been sent"}


@router.post("/reset-password")
def reset_password(data: ResetPasswordIn, db: Session = Depends(get_session)):
    user = db.exec(select(User).where(User.email == data.email)).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.reset_token_used or not user.reset_token_sha1 or user.reset_token_sha1 != data.token:
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    if not user.reset_token_expires_at or user.reset_token_expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    existing_password = db.exec(select(Password).where(Password.user_id == user.id)).first()

    if existing_password and verify_password(data.new_password, existing_password.password_hash, existing_password.password_salt):
        raise HTTPException(status_code=400, detail="Cannot reuse your current password")

    new_digest, new_salt = hash_password(data.new_password)

    if existing_password:
        existing_password.password_hash = new_digest
        existing_password.password_salt = new_salt
        existing_password.updated_at = datetime.utcnow()
    else:
        new_pwd = Password(user_id=user.id, password_hash=new_digest, password_salt=new_salt)
        db.add(new_pwd)

    user.reset_token_used = True
    user.reset_token_sha1 = None
    user.reset_token_expires_at = None
    db.add(user)

    db.add(UserEvent(user_id=user.id, event_type=UserEventType.PASSWORD_RESET, description="Password reset completed"))

    db.commit()

    return {"detail": "Password reset successfully"}

