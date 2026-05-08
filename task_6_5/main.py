"""
Задание 6.5
JWT + регистрация + rate limiting (slowapi).
- POST /register: 1 запрос/мин, bcrypt-хеширование, 409 если есть.
- POST /login: 5 запросов/мин, secrets.compare_digest по username,
  bcrypt verify пароля, 404 / 401 / 200 + JWT.
- GET /protected_resource: проверка JWT.
"""
import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Dict

import jwt
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from passlib.context import CryptContext
from pydantic import BaseModel
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


# ---------- Конфигурация ----------
SECRET_KEY = os.getenv("JWT_SECRET", "change-me-in-production-please")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# ---------- Rate limiter ----------
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(title="KR3 - Task 6.5: JWT + Register + Rate Limit")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# ---------- Хеширование ----------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# In-memory хранилище: username -> hashed_password
fake_users_db: Dict[str, str] = {}


# ---------- Модели ----------
class UserCredentials(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- JWT helpers ----------
def create_access_token(subject: str) -> str:
    expire = datetime.now(tz=timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


bearer_scheme = HTTPBearer()


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    try:
        payload = jwt.decode(creds.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    username = payload.get("sub")
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return username


# ---------- Поиск пользователя через secrets.compare_digest ----------
def find_user(username: str) -> str | None:
    """
    Возвращает hashed_password или None.
    Использует secrets.compare_digest, чтобы избежать тайминг-атак на username.
    """
    provided = username.encode("utf-8")
    found_hash: str | None = None
    for stored, hashed in fake_users_db.items():
        if secrets.compare_digest(provided, stored.encode("utf-8")):
            found_hash = hashed
    return found_hash


# ---------- Маршруты ----------
@app.post("/register", status_code=status.HTTP_201_CREATED)
@limiter.limit("1/minute")
def register(request: Request, user: UserCredentials):
    if user.username in fake_users_db:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists",
        )
    fake_users_db[user.username] = pwd_context.hash(user.password)
    return {"message": "New user created"}


@app.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
def login(request: Request, user: UserCredentials):
    hashed = find_user(user.username)
    if hashed is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    if not pwd_context.verify(user.password, hashed):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization failed",
        )
    return TokenResponse(access_token=create_access_token(user.username))


@app.get("/protected_resource")
def protected_resource(username: str = Depends(get_current_user)):
    return {"message": "Access granted", "user": username}
