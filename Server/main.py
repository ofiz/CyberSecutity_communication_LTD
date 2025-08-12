from fastapi import FastAPI, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr
from typing import Optional

app = FastAPI()


class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    username: str
    password: str

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    token: str
    new_password: str

def get_current_user():
    # Replace with actual auth logic (token/session)
    # Raise HTTPException if not authenticated
    return "dummy_user"

# --- Endpoints ---

@app.post("/register", status_code=status.HTTP_201_CREATED)
async def register(data: RegisterRequest):
    # TODO: Validate password complexity from config
    # TODO: Hash password with HMAC+Salt and save user to DB
    # If fail, raise HTTPException(status_code=400, detail="...")
    return {"message": "User registered successfully."}


@app.post("/login")
async def login(data: LoginRequest):
    # TODO: Check user/password, enforce login attempt limits
    # If fail, raise HTTPException(status_code=401, detail="Invalid username or password.")
    return {"message": "Login successful.", "token": "fake-jwt-token"}


@app.post("/password/change")
async def change_password(data: ChangePasswordRequest, current_user: str = Depends(get_current_user)):
    # TODO: Validate old password, validate new password complexity & history
    # If fail, raise HTTPException(status_code=400, detail="Old password incorrect or complexity fail.")
    return {"message": "Password changed successfully."}


@app.post("/password/forgot")
async def forgot_password(data: ForgotPasswordRequest):
    # TODO: Generate SHA-1 token, send email to user
    # If email not found, raise HTTPException(status_code=404, detail="Email not found.")
    return {"message": "Password reset token sent to your email."}


@app.post("/password/reset")
async def reset_password(data: ResetPasswordRequest):
    # TODO: Verify token and reset password with complexity check
    # If fail, raise HTTPException(status_code=400, detail="Invalid token or complexity fail.")
    return {"message": "Password reset successfully."}

