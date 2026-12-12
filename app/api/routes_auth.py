import hashlib
import secrets
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models import User, UserSession

router = APIRouter(prefix="/auth", tags=["Authentication"])


def hash_password(password: str) -> str:
    """Hash a password securely using PBKDF2 with SHA-256 and a random salt."""
    salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}:{key.hex()}"


def verify_password(stored: str, password: str) -> bool:
    """Verify a plain password against the stored salt:hash string."""
    if not stored or ":" not in stored:
        return False
    salt, key_hex = stored.split(":", 1)
    check = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return check.hex() == key_hex


def get_current_user_optional(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    """Extract authenticated user from cookie or Authorization header."""
    token = request.cookies.get("session_token")
    if not token:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:].strip()

    if not token:
        return None

    session_rec = db.query(UserSession).filter(UserSession.token == token).first()
    if not session_rec:
        return None

    return db.query(User).filter(User.id == session_rec.user_id).first()


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    dietary_preference: Optional[str] = None
    allergies: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/register")
def register(req: RegisterRequest, response: Response, db: Session = Depends(get_db)):
    email = req.email.strip().lower()
    name = req.name.strip()
    if not email or not req.password or not name:
        raise HTTPException(status_code=400, detail="Name, email, and password are required")

    existing = db.query(User).filter(User.email == email).first()
    if existing:
        if existing.password_hash:
            raise HTTPException(status_code=400, detail="Account with this email already exists. Please sign in.")
        # User existed from previous profile creation without password: set password
        existing.name = name
        existing.password_hash = hash_password(req.password)
        if req.dietary_preference:
            existing.dietary_preference = req.dietary_preference
        if req.allergies:
            existing.allergies = req.allergies
        user = existing
    else:
        user = User(
            name=name,
            email=email,
            password_hash=hash_password(req.password),
            dietary_preference=req.dietary_preference,
            allergies=req.allergies
        )
        db.add(user)

    db.commit()
    db.refresh(user)

    # Create session token
    token = secrets.token_urlsafe(32)
    session_rec = UserSession(token=token, user_id=user.id)
    db.add(session_rec)
    db.commit()

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        max_age=30 * 86400,
        samesite="lax",
        path="/"
    )

    return {
        "success": True,
        "message": f"Welcome, {user.name}!",
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "dietary_preference": user.dietary_preference,
            "allergies": user.allergies,
        }
    }


@router.post("/login")
def login(req: LoginRequest, response: Response, db: Session = Depends(get_db)):
    email = req.email.strip().lower()
    if not email or not req.password:
        raise HTTPException(status_code=400, detail="Email and password are required")

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=401, detail="No account found with this email")

    if user.email.endswith("@family.local") or not user.password_hash:
        raise HTTPException(
            status_code=401,
            detail="This profile does not have direct login credentials. Sign in with the primary family account."
        )
    if not verify_password(user.password_hash, req.password):
        raise HTTPException(status_code=401, detail="Incorrect password. Please try again.")

    token = secrets.token_urlsafe(32)
    session_rec = UserSession(token=token, user_id=user.id)
    db.add(session_rec)
    db.commit()

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        max_age=30 * 86400,
        samesite="lax",
        path="/"
    )

    return {
        "success": True,
        "message": f"Welcome back, {user.name}!",
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "dietary_preference": user.dietary_preference,
            "allergies": user.allergies,
        }
    }


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    token = request.cookies.get("session_token")
    if token:
        db.query(UserSession).filter(UserSession.token == token).delete()
        db.commit()

    response.delete_cookie(key="session_token", path="/")
    return {"success": True, "message": "Logged out successfully"}


@router.get("/me")
def me(request: Request, db: Session = Depends(get_db)):
    user = get_current_user_optional(request, db)
    if not user:
        return {"authenticated": False, "user": None}

    # Fetch this user's family members
    family = db.query(User).filter(User.parent_id == user.id).all()
    members = [{"id": user.id, "name": user.name, "allergies": user.allergies, "is_main": True}]
    for m in family:
        members.append({"id": m.id, "name": m.name, "allergies": m.allergies, "is_main": False})

    return {
        "authenticated": True,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "dietary_preference": user.dietary_preference,
            "allergies": user.allergies,
            "family_members": members
        }
    }

