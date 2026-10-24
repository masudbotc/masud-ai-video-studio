from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/auth")


class SignInRequest(BaseModel):
    email: str
    password: str


class SignUpRequest(BaseModel):
    email: str
    password: str


@router.post("/signup")
def signup(payload: SignUpRequest):
    return {
        "message": "Sign up successful",
        "user": {"email": payload.email, "plan": "free"},
        "demo_mode": True,
    }


@router.post("/signin")
def signin(payload: SignInRequest):
    return {
        "message": "Sign in successful",
        "user": {"email": payload.email, "plan": "free"},
        "token": "demo-jwt-token",
    }
