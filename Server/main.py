from __future__ import annotations
import logging
# FastAPI core
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# DB
from sqlmodel import Session, select
from db.session import get_session, init_db
from db.session import engine
from db import base  # this will import all models so SQLModel knows about them

# Models
from db.models.user import User
from db.models.customer import Customer
from db.models.plan import Plan
from db.models.user_event import UserEvent, UserEventType

# Password policy & hashing (HMAC-SHA256 + salt as per spec)
import os, hmac, hashlib
from pydantic import BaseModel, EmailStr


# ---------- Security helpers  ----------

def _hash_password(password: str, salt: bytes | None = None) -> tuple[str, str]:
    """Return (digest_hex, salt_hex) using HMAC-SHA256."""
    salt = salt or os.urandom(32)
    digest = hmac.new(salt, password.encode("utf-8"), hashlib.sha256).hexdigest()
    return digest, salt.hex()

def _verify_password(password: str, digest_hex: str, salt_hex: str) -> bool:
    """Constant-time equality check."""
    salt = bytes.fromhex(salt_hex)
    calc = hmac.new(salt, password.encode("utf-8"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(calc, digest_hex)


# ---------- Pydantic request ----------

class RegisterIn(BaseModel):
    username: str
    email: EmailStr
    password: str

class LoginIn(BaseModel):
    username: str
    password: str

class CustomerCreateIn(BaseModel):
    full_name: str
    email: EmailStr
    phone: str
    plan_id: int | None = None

class CustomerUpdateIn(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    plan_id: int | None = None
    active: bool | None = None


# ---------- App instance & middleware ----------

app = FastAPI(title="CommunicationLTD", version="1.0.0", docs_url="/docs", redoc_url=None)

@app.on_event("startup")
def on_startup():
    init_db()

# CORS (lock this down in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.middleware("http")
async def security_headers(request: Request, call_next):
    """Adds minimal security headers (helps reduce XSS and Clickjacking risk)."""
    res = await call_next(request)

    # Prevent MIME type sniffing → reduces XSS risk
    res.headers["X-Content-Type-Options"] = "nosniff"

    # Prevent loading in <iframe> → mitigates Clickjacking
    res.headers["X-Frame-Options"] = "DENY"

    # Hide referrer info → prevents sensitive data leaks
    res.headers["Referrer-Policy"] = "no-referrer"

    return res

# --- logger init ---
logger = logging.getLogger("app")
if not logger.handlers:  # avoid duplicate handlers in reloads
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s"
    )

# --- global exception handler ---
# --- global exception handler ---
@app.exception_handler(Exception)
async def unhandled_exc_handler(request: Request, exc: Exception):
    """Hide details from client; log server-side."""
    client_ip = request.client.host if request.client else "unknown"
    path = request.url.path
    method = request.method

    # Log message + stack trace + the exception object
    logger.error(
        "Unhandled error: %s %s from %s",
        method, path, client_ip,
        exc_info=exc
    )

    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}


# ---------- Auth endpoints (register & login) ----------

@app.post("/api/v1/auth/register", tags=["auth"])  # User registration endpoint
def register(data: RegisterIn, db: Session = Depends(get_session)):
    # Check if username/email already exists
    if db.exec(select(User).where(User.username == data.username)).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    if db.exec(select(User).where(User.email == data.email)).first():
        raise HTTPException(status_code=400, detail="Email already exists")

    # Hash password + store salt
    digest, salt_hex = _hash_password(data.password)
    user = User(username=data.username, email=str(data.email), pwd_hash=digest, pwd_salt=salt_hex)
    db.add(user)
    db.commit()
    db.refresh(user)

    # Audit event (CREATE_USER)
    db.add(UserEvent(user_id=user.id, event_type=UserEventType.CREATE_USER, description="User registered"))
    db.commit()

    return {"id": user.id, "username": user.username, "email": user.email}


@app.post("/api/v1/auth/login", tags=["auth"])  # User login endpoint
def login(data: LoginIn, db: Session = Depends(get_session)):
    # Find user by username
    user = db.exec(select(User).where(User.username == data.username)).first()

    # Verify password with stored hash + salt
    ok = bool(user) and _verify_password(data.password, user.pwd_hash, user.pwd_salt)

    # Audit event (LOGIN or FAILED_LOGIN)
    evt = UserEventType.LOGIN if ok else UserEventType.FAILED_LOGIN
    db.add(UserEvent(user_id=user.id if user else None, event_type=evt))
    db.commit()

    if not ok:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    # Future: return JWT instead
    return {"message": "login ok"}


# ---------- Customers CRUD ----------

@app.post("/api/v1/customers", tags=["customers"])
def create_customer(payload: CustomerCreateIn, db: Session = Depends(get_session)):
    # Validate plan_id if provided
    if payload.plan_id is not None:
        if not db.exec(select(Plan).where(Plan.id == payload.plan_id)).first():
            raise HTTPException(status_code=400, detail="plan_id not found")

    # Create new customer object
    cust = Customer(
        full_name=payload.full_name,
        email=str(payload.email),
        phone=payload.phone,
        plan_id=payload.plan_id,
    )
    db.add(cust)        # Add to session
    db.commit()         # Commit transaction
    db.refresh(cust)    # Refresh with DB values
    return cust         # Return created customer


@app.get("/api/v1/customers", tags=["customers"])
def list_customers(db: Session = Depends(get_session)):
    rows = db.exec(select(Customer)).all()  # Fetch all customers
    return rows


@app.get("/api/v1/customers/{customer_id}", tags=["customers"])
def get_customer(customer_id: int, db: Session = Depends(get_session)):
    cust = db.get(Customer, customer_id)  # Get by primary key
    if not cust:
        raise HTTPException(status_code=404, detail="Customer not found")
    return cust


@app.put("/api/v1/customers/{customer_id}", tags=["customers"])
def update_customer(customer_id: int, data: CustomerUpdateIn, db: Session = Depends(get_session)):
    cust = db.get(Customer, customer_id)  # Fetch customer
    if not cust:
        raise HTTPException(status_code=404, detail="Customer not found")

    # Update fields only if provided
    if data.email is not None:
        cust.email = str(data.email)
    if data.full_name is not None:
        cust.full_name = data.full_name
    if data.phone is not None:
        cust.phone = data.phone
    if data.plan_id is not None:
        if not db.exec(select(Plan).where(Plan.id == data.plan_id)).first():
            raise HTTPException(status_code=400, detail="plan_id not found")
        cust.plan_id = data.plan_id
    if data.active is not None:
        cust.active = data.active

    db.add(cust)        # Save changes
    db.commit()
    db.refresh(cust)
    return cust         # Return updated customer


@app.delete("/api/v1/customers/{customer_id}", tags=["customers"])
def delete_customer(customer_id: int, db: Session = Depends(get_session)):
    cust = db.get(Customer, customer_id)  # Fetch customer
    if not cust:
        raise HTTPException(status_code=404, detail="Customer not found")
    db.delete(cust)     # Mark for deletion
    db.commit()         # Commit delete
    return {"deleted": customer_id}
