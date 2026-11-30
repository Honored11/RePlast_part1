"""AUTHENTICATION MODULE — register, log in and inspect the signed-in demo user.

Tokens are random opaque strings stored in memory. This is a learning prototype,
not production-grade authentication; sessions disappear when the server restarts.
"""
import hashlib
import secrets
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.schemas import UserRegister, LoginRequest, UserOut, TokenOut
from app.stores import auth

router = APIRouter()
bearer = HTTPBearer(auto_error=False)

def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000).hex()
    return salt, digest

def public_user(user: dict) -> dict:
    return {key: user[key] for key in ("id", "email", "full_name", "role", "created_at")}

@router.post("/auth/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister):
    email = payload.email.strip().lower()
    if auth.get_user_by_email(email):
        raise HTTPException(409, "An account with this email already exists")
    salt, password_hash = hash_password(payload.password)
    user = {"id": uuid4(), "email": email, "full_name": payload.full_name.strip(),
            "role": payload.role, "password_salt": salt, "password_hash": password_hash,
            "created_at": datetime.now(timezone.utc).replace(microsecond=0)}
    auth.add_user(user)
    return public_user(user)

@router.post("/auth/login", response_model=TokenOut)
def login(payload: LoginRequest):
    user = auth.get_user_by_email(payload.email.strip().lower())
    if user is None:
        raise HTTPException(401, "Invalid email or password")
    _, candidate = hash_password(payload.password, user["password_salt"])
    if not secrets.compare_digest(candidate, user["password_hash"]):
        raise HTTPException(401, "Invalid email or password")
    token = secrets.token_urlsafe(32)
    auth.add_session(token, user["id"])
    return {"access_token": token, "token_type": "bearer", "user": public_user(user)}

def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if credentials is None:
        raise HTTPException(401, "Bearer access token required")
    user = auth.get_session_user(credentials.credentials)
    if user is None:
        raise HTTPException(401, "Invalid or expired access token")
    return public_user(user)

@router.get("/auth/me", response_model=UserOut)
def get_me(current_user: dict = Depends(get_current_user)):
    return current_user
