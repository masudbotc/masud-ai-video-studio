import hashlib
import smtplib
import time
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from fastapi import APIRouter, Depends, HTTPException, Request, status
import jwt
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import PasswordResetToken, User
from app.security import (
    create_access_token,
    create_password_reset_token,
    decode_password_reset_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.config import settings

router = APIRouter(prefix="/auth")

auth_attempts: dict[str, list[float]] = {}


def check_auth_rate_limit(request: Request, key: str, limit: int = 10) -> None:
    now = time.monotonic()
    bucket = f"{key}:{request.client.host if request.client else 'unknown'}"
    timestamps = [stamp for stamp in auth_attempts.get(bucket, []) if now - stamp < 900]
    if len(timestamps) >= limit:
        raise HTTPException(status_code=429, detail="Too many attempts; try again later")
    timestamps.append(now)
    auth_attempts[bucket] = timestamps


class AuthRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=254)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        email = value.strip().lower()
        if "@" not in email or email.startswith("@") or email.endswith("@"):
            raise ValueError("Enter a valid email address")
        return email


class SignUpRequest(AuthRequest):
    password: str = Field(..., min_length=8, max_length=128)


class PasswordResetRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=254)


class PasswordResetConfirm(BaseModel):
    token: str
    password: str = Field(..., min_length=8, max_length=128)


def auth_response(user: User) -> dict:
    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "user": {"id": user.id, "email": user.email, "plan": user.plan},
    }


@router.post("/signup")
def signup(payload: SignUpRequest, request: Request, db: Session = Depends(get_db)):
    check_auth_rate_limit(request, "signup", 5)
    user = User(email=payload.email, password_hash=hash_password(payload.password))
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        ) from None
    return auth_response(user)


@router.post("/signin")
def signin(payload: AuthRequest, request: Request, db: Session = Depends(get_db)):
    check_auth_rate_limit(request, "signin", 10)
    user = db.query(User).filter(User.email == payload.email).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return auth_response(user)


@router.get("/me")
def get_me(user: User = Depends(get_current_user)):
    return {"id": user.id, "email": user.email, "plan": user.plan}


def send_reset_email(email: str, token: str) -> None:
    if not settings.smtp_host or not settings.smtp_from:
        raise RuntimeError("SMTP is not configured")
    message = EmailMessage()
    message["Subject"] = "Masud AI Video Studio password reset"
    message["From"] = settings.smtp_from
    message["To"] = email
    message.set_content(
        "Use this password reset token in the app within 30 minutes:\n\n"
        f"{token}\n\nIf you did not request this, ignore this email."
    )
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as smtp:
        smtp.ehlo()
        smtp.starttls()
        if settings.smtp_user:
            smtp.login(settings.smtp_user, settings.smtp_password)
        smtp.send_message(message)


@router.post("/forgot-password")
def forgot_password(payload: PasswordResetRequest, request: Request, db: Session = Depends(get_db)):
    check_auth_rate_limit(request, "forgot", 5)
    normalized = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized).first()
    if user:
        token = create_password_reset_token(user.id)
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        db.query(PasswordResetToken).filter(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.used_at.is_(None),
        ).update({"used_at": datetime.now(timezone.utc)})
        db.add(PasswordResetToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
        ))
        db.commit()
        try:
            send_reset_email(user.email, token)
        except RuntimeError:
            if settings.environment.lower() == "development":
                return {"message": "If the account exists, reset instructions will be sent.", "development_token": token}
            raise HTTPException(status_code=503, detail="Password reset email is temporarily unavailable") from None
        except smtplib.SMTPException:
            raise HTTPException(status_code=503, detail="Password reset email is temporarily unavailable") from None
    return {"message": "If the account exists, reset instructions will be sent."}


@router.post("/reset-password")
def reset_password(payload: PasswordResetConfirm, request: Request, db: Session = Depends(get_db)):
    check_auth_rate_limit(request, "reset", 5)
    try:
        user_id = decode_password_reset_token(payload.token)
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Invalid or expired reset token") from None

    token_hash = hashlib.sha256(payload.token.encode()).hexdigest()
    reset = db.query(PasswordResetToken).filter(
        PasswordResetToken.token_hash == token_hash,
        PasswordResetToken.user_id == user_id,
        PasswordResetToken.used_at.is_(None),
        PasswordResetToken.expires_at > datetime.now(timezone.utc),
    ).first()
    if reset is None:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
    user.password_hash = hash_password(payload.password)
    reset.used_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Password updated successfully"}
