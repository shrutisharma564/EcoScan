import re
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from db import get_db
from models import User
from security import create_token, current_user, hash_password, rate_limit, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class SignupReq(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    email: str = Field(max_length=255)
    password: str = Field(min_length=8, max_length=72)


class LoginReq(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(min_length=1, max_length=72)


class ProfileReq(BaseModel):
    name: str = Field(min_length=1, max_length=80)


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


@router.get("/me")
def me(user: User = Depends(current_user)):
    return {"user": user.to_dict()}


@router.patch("/me")
def update_me(req: ProfileReq, user: User = Depends(current_user), db: Session = Depends(get_db)):
    user.name = req.name.strip()
    db.commit()
    return {"user": user.to_dict()}
