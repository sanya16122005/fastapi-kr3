"""
Задание 6.3
Управление документацией в зависимости от MODE (DEV/PROD).
- DEV: /docs и /openapi.json под Basic Auth, /redoc скрыт.
- PROD: /docs, /openapi.json, /redoc → 404.
"""
import os
import secrets
from typing import Dict

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from passlib.context import CryptContext
from pydantic import BaseModel

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ---------- Конфигурация окружения ----------
MODE = os.getenv("MODE", "DEV").upper()
if MODE not in {"DEV", "PROD"}:
    raise RuntimeError(
        f"Invalid MODE='{MODE}'. Allowed values: DEV, PROD"
    )

DOCS_USER = os.getenv("DOCS_USER", "docs_admin")
DOCS_PASSWORD = os.getenv("DOCS_PASSWORD", "docs_secret")

# ---------- Инициализация приложения ----------
# В PROD-режиме отключаем все стандартные эндпоинты документации.
if MODE == "PROD":
    app = FastAPI(
        title="KR3 - Task 6.3",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
else:
    # В DEV redoc скрыт, /docs и /openapi.json переопределим вручную ниже.
    app = FastAPI(
        title="KR3 - Task 6.3",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

security = HTTPBasic()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ---------- Зависимость аутентификации для /docs ----------
def verify_docs_credentials(
    credentials: HTTPBasicCredentials = Depends(security),
) -> str:
    correct_username = secrets.compare_digest(
        credentials.username.encode("utf-8"),
        DOCS_USER.encode("utf-8"),
    )
    correct_password = secrets.compare_digest(
        credentials.password.encode("utf-8"),
        DOCS_PASSWORD.encode("utf-8"),
    )
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


# ---------- Кастомные роуты документации (только в DEV) ----------
if MODE == "DEV":

    @app.get("/docs", include_in_schema=False)
    async def custom_swagger_ui(_: str = Depends(verify_docs_credentials)):
        return get_swagger_ui_html(
            openapi_url="/openapi.json",
            title="KR3 - Swagger UI",
        )

    @app.get("/openapi.json", include_in_schema=False)
    async def custom_openapi(_: str = Depends(verify_docs_credentials)):
        return JSONResponse(
            get_openapi(
                title=app.title,
                version=app.version,
                routes=app.routes,
            )
        )


# ---------- Доменная логика из 6.2 (DRY) ----------
class UserBase(BaseModel):
    username: str


class User(UserBase):
    password: str


class UserInDB(UserBase):
    hashed_password: str


fake_users_db: Dict[str, UserInDB] = {}


def auth_user(
    credentials: HTTPBasicCredentials = Depends(security),
) -> UserInDB:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Basic"},
    )

    matched_user: UserInDB | None = None
    provided = credentials.username.encode("utf-8")
    for stored_username, user in fake_users_db.items():
        if secrets.compare_digest(provided, stored_username.encode("utf-8")):
            matched_user = user

    if matched_user is None:
        pwd_context.verify(
            credentials.password,
            "$2b$12$KIXQk1z7q7zQjFp0d5kQXuqkTk1wXoQ1m3HhYx5G4y6mBxJrW0Aaa",
        )
        raise unauthorized

    if not pwd_context.verify(credentials.password, matched_user.hashed_password):
        raise unauthorized

    return matched_user


@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: User):
    if user.username in fake_users_db:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists",
        )
    fake_users_db[user.username] = UserInDB(
        username=user.username,
        hashed_password=pwd_context.hash(user.password),
    )
    return {"message": f"User '{user.username}' successfully registered"}


@app.get("/login")
def login(user: UserInDB = Depends(auth_user)):
    return {"message": f"Welcome, {user.username}!"}


@app.get("/")
def root():
    return {"mode": MODE, "hint": "Try /docs (DEV-only)"}
