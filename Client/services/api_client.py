import os, re, requests
from urllib.parse import urljoin
from dotenv import load_dotenv

load_dotenv()
API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/") + "/"


class ApiError(Exception):
    pass


def _url(path: str) -> str:
    return urljoin(API_BASE, path.lstrip("/"))


# ---------- Auth ----------
def register(username, email, password):
    r = requests.post(_url("/api/v1/auth/register"), json={
        "username": username, "email": email, "password": password
    })
    if r.status_code >= 400:
        raise ApiError(r.json().get("detail", "Register failed"))
    return r.json()


def login(username, password):
    r = requests.post(_url("/api/v1/auth/login"), json={
        "username": username, "password": password
    })

    if r.status_code >= 400:
        try:
            detail = r.json().get("detail", "")
        except Exception:
            detail = ""

        # --- Specific cases ---
        if r.status_code == 401:
            if "user not found" in detail.lower():
                raise ApiError("User not found")
            if "password not set" in detail.lower():
                raise ApiError("Password not set for this user")
            if "incorrect password" in detail.lower():
                raise ApiError("Incorrect password")
            raise ApiError(detail or "Invalid credentials")

        if r.status_code == 422:
            raise ApiError("Password does not meet requirements")

        if r.status_code == 423:
            raise ApiError(detail or "Account is temporarily locked")

        raise ApiError(detail or "Login failed")

    return r.json()



def change_password(username, current_password, new_password):
    r = requests.post(_url("/api/v1/auth/change-password"), json={
        "username": username, "current_password": current_password, "new_password": new_password
    })
    if r.status_code >= 400:
        raise ApiError(r.json().get("detail", "Change password failed"))
    return r.json()


def forgot_password(email):
    r = requests.post(_url("/api/v1/auth/forgot-password"), json={"email": email})
    if r.status_code >= 400:
        raise ApiError(r.json().get("detail", "Request failed"))
    return r.json()


def reset_password(email, token, new_password):
    if not re.fullmatch(r"[a-f0-9]{40}", token):
        raise ApiError("Invalid reset code format")
    r = requests.post(_url("/api/v1/auth/reset-password"), json={
        "email": email, "token": token, "new_password": new_password
    })
    if r.status_code >= 400:
        raise ApiError(r.json().get("detail", "Reset failed"))
    return r.json()


# ---------- Customers ----------
def list_customers():
    r = requests.get(_url("/api/v1/customers"))
    r.raise_for_status()
    return r.json()


def create_customer(full_name, email, phone, plan_id=None):
    payload = {"full_name": full_name, "email": email, "phone": phone, "plan_id": plan_id}
    r = requests.post(_url("/api/v1/customers"), json=payload)
    if r.status_code >= 400:
        raise ApiError(r.json().get("detail", "Create failed"))
    return r.json()


# ---------- Plans ----------
def list_plans():
    r = requests.get(_url("/api/v1/plans"))
    r.raise_for_status()
    return r.json()
