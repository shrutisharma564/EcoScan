import hashlib
import os
import re
import secrets
from datetime import timedelta
from urllib.parse import quote

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from db import get_db
from models import PasswordResetToken, User, aware, utcnow
from security import create_token, current_user, hash_password, rate_limit, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])
EMAIL = re.compile(r"^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$")
RESET_MINUTES = 30


class SignupReq(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    email: str = Field(max_length=255)
    password: str = Field(min_length=8, max_length=72)


class LoginReq(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(min_length=1, max_length=72)


class ProfileReq(BaseModel):
    name: str = Field(min_length=1, max_length=80)


class ForgotPasswordReq(BaseModel):
    email: str = Field(max_length=255)


class ResetPasswordReq(BaseModel):
    token: str = Field(min_length=20, max_length=200)
    password: str = Field(min_length=8, max_length=72)


def _send_reset_email(email: str, token: str):
    api_key = os.getenv("RESEND_API_KEY")
    sender = os.getenv("EMAIL_FROM")
    frontend_url = os.getenv("FRONTEND_URL", "").rstrip("/")
    if not api_key or not sender or not frontend_url:
        raise HTTPException(503, "Password reset email is not configured yet. Please contact support.")
    link = f"{frontend_url}/#reset-password?token={quote(token)}"
    try:
        response = httpx.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "from": sender,
                "to": [email],
                "subject": "Reset your EcoScan password",
                "html": f'<div style="font-family:Arial,sans-serif;max-width:560px;margin:auto"><h2>Reset your EcoScan password</h2><p>We received a request to reset your password.</p><p><a href="{link}" style="background:#1f5d3a;color:white;padding:12px 20px;border-radius:8px;text-decoration:none">Reset password</a></p><p>This link expires in {RESET_MINUTES} minutes and can be used only once.</p><p>If you did not request this, you can ignore this email.</p></div>',
            },
            timeout=15,
        )
        response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(502, "Could not send the reset email. Please try again later.")


def _create_reset(db: Session, user: User):
    db.query(PasswordResetToken).filter(
        PasswordResetToken.user_id == user.id,
        PasswordResetToken.used_at.is_(None),
    ).delete(synchronize_session=False)
    raw = secrets.token_urlsafe(32)
    record = PasswordResetToken(
        user_id=user.id,
        token_hash=hashlib.sha256(raw.encode()).hexdigest(),
        expires_at=utcnow() + timedelta(minutes=RESET_MINUTES),
    )
    db.add(record)
    db.commit()
    try:
        _send_reset_email(user.email, raw)
    except Exception:
        db.delete(record)
        db.commit()
        raise


@router.post("/signup", status_code=201, dependencies=[Depends(rate_limit(10, 60))])
def signup(req: SignupReq, db: Session = Depends(get_db)):
    email = req.email.strip().lower()
    if not EMAIL.match(email):
        raise HTTPException(422, "Enter a valid email address")
    if len(req.password.encode("utf-8")) > 72:
        raise HTTPException(422, "Password is too long")
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "An account with this email already exists")
    user = User(name=req.name.strip(), email=email, password_hash=hash_password(req.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "An account with this email already exists")
    return {"token": create_token(user.id), "user": user.to_dict()}


@router.post("/login", dependencies=[Depends(rate_limit(10, 60))])
def login(req: LoginReq, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email.strip().lower()).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    return {"token": create_token(user.id), "user": user.to_dict()}


@router.post("/forgot-password", dependencies=[Depends(rate_limit(5, 300))])
def forgot_password(req: ForgotPasswordReq, db: Session = Depends(get_db)):
    email = req.email.strip().lower()
    if not EMAIL.match(email):
        raise HTTPException(422, "Enter a valid email address")
    user = db.query(User).filter(User.email == email).first()
    if user:
        _create_reset(db, user)
    return {"message": "If an account exists for this email, a password reset link has been sent."}


@router.post("/change-password-link", dependencies=[Depends(rate_limit(5, 300))])
def change_password_link(user: User = Depends(current_user), db: Session = Depends(get_db)):
    _create_reset(db, user)
    return {"message": "A password reset link has been sent to your registered email."}


@router.post("/reset-password", dependencies=[Depends(rate_limit(10, 300))])
def reset_password(req: ResetPasswordReq, db: Session = Depends(get_db)):
    if len(req.password.encode("utf-8")) > 72:
        raise HTTPException(422, "Password is too long")
    digest = hashlib.sha256(req.token.encode()).hexdigest()
    record = db.query(PasswordResetToken).filter(PasswordResetToken.token_hash == digest).first()
    if not record or record.used_at is not None or aware(record.expires_at) <= utcnow():
        raise HTTPException(400, "This reset link is invalid or expired. Please request a new one.")
    user = db.get(User, record.user_id)
    if not user:
        raise HTTPException(400, "This reset link is invalid or expired. Please request a new one.")
    user.password_hash = hash_password(req.password)
    record.used_at = utcnow()
    db.query(PasswordResetToken).filter(
        PasswordResetToken.user_id == user.id,
        PasswordResetToken.id != record.id,
    ).delete(synchronize_session=False)
    db.commit()
    return {"message": "Password updated successfully. Please log in with your new password."}


@router.get("/me")
def me(user: User = Depends(current_user)):
    return {"user": user.to_dict()}


@router.patch("/me")
def update_me(req: ProfileReq, user: User = Depends(current_user), db: Session = Depends(get_db)):
    user.name = req.name.strip()
    db.commit()
    return {"user": user.to_dict()}
