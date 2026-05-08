"""
Задание 6.2
Безопасная аутентификация: регистрация + логин с bcrypt-хешами,
secrets.compare_digest для имени пользователя, защита от тайминг-атак.
"""
import secrets
from typing import Dict

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from passlib.context import CryptContext
from pydantic import BaseModel

app = FastAPI(title="KR3 - Task 6.2: Hashed Auth")

security = HTTPBasic()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ----- Pydantic-модели -----
class UserBase(BaseModel):
    username: str


class User(UserBase):
    password: str


class UserInDB(UserBase):
    hashed_password: str


# ----- In-memory "база" -----
fake_users_db: Dict[str, UserInDB] = {}


# ----- Зависимость аутентификации -----
def auth_user(
    credentials: HTTPBasicCredentials = Depends(security),
) -> UserInDB:
    """
    Извлекает username/password из Basic Auth, ищет пользователя в БД,
    проверяет хеш пароля. Возвращает UserInDB или поднимает 401.
    """
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Basic"},
    )

    # Безопасное сравнение имени пользователя — обходим все ключи,
    # чтобы время ответа не зависело от того, нашёлся ли юзер.
    matched_user: UserInDB | None = None
    provided = credentials.username.encode("utf-8")
    for stored_username, user in fake_users_db.items():
        if secrets.compare_digest(provided, stored_username.encode("utf-8")):
            matched_user = user

    if matched_user is None:
        # Прогоняем dummy-verify, чтобы время ответа было сопоставимым
        pwd_context.verify(
            credentials.password,
            "$2b$12$KIXQk1z7q7zQjFp0d5kQXuqkTk1wXoQ1m3HhYx5G4y6mBxJrW0Aaa",
        )
        raise unauthorized

    if not pwd_context.verify(credentials.password, matched_user.hashed_password):
        raise unauthorized

    return matched_user


# ----- Маршруты -----
@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: User):
    if user.username in fake_users_db:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists",
        )
    hashed = pwd_context.hash(user.password)
    fake_users_db[user.username] = UserInDB(
        username=user.username, hashed_password=hashed
    )
    return {"message": f"User '{user.username}' successfully registered"}


@app.get("/login")
def login(user: UserInDB = Depends(auth_user)):
    return {"message": f"Welcome, {user.username}!"}
