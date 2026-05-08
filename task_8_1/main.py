"""
Задание 8.1
SQLite + FastAPI: эндпоинт POST /register, который сохраняет пользователя
в таблицу users (без SQLAlchemy, без хеширования — по условию).
"""
from fastapi import FastAPI
from pydantic import BaseModel

from database import get_db_connection, init_db

# Создаём таблицу при старте
init_db()

app = FastAPI(title="KR3 - Task 8.1: SQLite Register")


class User(BaseModel):
    username: str
    password: str


@app.post("/register")
def register(user: User):
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (user.username, user.password),
        )
        conn.commit()
    finally:
        conn.close()
    return {"message": "User registered successfully!"}
