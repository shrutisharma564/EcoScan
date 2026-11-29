import os, time
from collections import defaultdict, deque
import bcrypt, jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from db import get_db
from models import User

_DEV = "dev-only-secret-change-me-in-production-0000"
SECRET = os.getenv("SECRET_KEY", _DEV)
if os.getenv("ENV") == "production" and SECRET == _DEV:
    raise RuntimeError("SECRET_KEY must be set in production")
TOKEN_DAYS = 7
_bearer = HTTPBearer(auto_error=False)
_hits = defaultdict(deque)


def hash_password(pw: str) -> str:
    return bcrypt.hashpw(pw.encode("utf-8"), bcrypt.gensalt()).decode()


def verify_password(pw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode("utf-8"), hashed.encode())
    except ValueError:
        return False


def create_token(user_id: int) -> str:
    return jwt.encode({"sub": str(user_id), "exp": int(time.time()) + TOKEN_DAYS * 86400}, SECRET, algorithm="HS256")


def current_user(creds: HTTPAuthorizationCredentials = Depends(_bearer), db: Session = Depends(get_db)) -> User:
    if not creds:
        raise HTTPException(401, "Please log in")
    try:
        uid = int(jwt.decode(creds.credentials, SECRET, algorithms=["HS256"])["sub"])
    except (jwt.PyJWTError, ValueError, KeyError):
        raise HTTPException(401, "Session expired. Please log in again")
    user = db.get(User, uid)
    if not user:
        raise HTTPException(401, "Account not found")
    return user


def rate_limit(limit=20, window=60):
    def dep(request: Request):
        ip = request.client.host if request.client else "unknown"
        q, t = _hits[(ip, request.url.path)], time.time()
        while q and t - q[0] > window:
            q.popleft()
        if len(q) >= limit:
            raise HTTPException(429, "Too many requests. Please slow down.")
        q.append(t)
    return dep
