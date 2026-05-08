"""
Задание 6.4
JWT-аутентификация в FastAPI с использованием PyJWT.
- POST /login: выдаёт access_token при валидных credentials.
- GET /protected_resource: требует валидный JWT в заголовке Authorization.
"""
import os
import random
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = FastAPI(title="KR3 - Task 6.4: JWT Auth")

# ---------- Конфигурация JWT ----------
SECRET_KEY = os.getenv("JWT_SECRET", "change-me-in-production-please")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

bearer_scheme = HTTPBearer()


# ---------- Модели ----------
class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Заглушка проверки логина ----------
def authenticate_user(username: str, password: str) -> bool:
    """
    Гипотетическая функция, валидирующая учётные данные.
    Здесь — заглушка через random.choice (по условию задачи).
    """
    if not username or not password:
        return False
    return random.choice([True, False])


# ---------- JWT helpers ----------
def create_access_token(subject: str) -> str:
    expire = datetime.now(tz=timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(
    creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    """Вернёт username из payload или поднимет 401."""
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

    username: str | None = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return username


# ---------- Маршруты ----------
@app.post("/login", response_model=TokenResponse)
def login(req: LoginRequest):
    if not authenticate_user(req.username, req.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    token = create_access_token(req.username)
    return TokenResponse(access_token=token)


@app.get("/protected_resource")
def protected_resource(username: str = Depends(decode_token)):
    return {"message": f"Hello, {username}! You accessed a protected resource."}
