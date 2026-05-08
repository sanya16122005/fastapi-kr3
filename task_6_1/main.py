"""
Задание 6.1
Защищённый базовой аутентификацией эндпоинт /login (GET).
"""
import secrets

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

app = FastAPI(title="KR3 - Task 6.1: Basic Auth")

security = HTTPBasic()

# Пара логин/пароль для проверки (в реальном проекте — из БД и в виде хеша)
VALID_USERNAME = "admin"
VALID_PASSWORD = "secret"


def verify_credentials(
    credentials: HTTPBasicCredentials = Depends(security),
) -> str:
    """
    Зависимость: проверяет имя пользователя и пароль.
    Использует secrets.compare_digest для защиты от тайминг-атак.
    При ошибке — 401 + WWW-Authenticate: Basic, чтобы браузер снова показал окно ввода.
    """
    correct_username = secrets.compare_digest(
        credentials.username.encode("utf-8"),
        VALID_USERNAME.encode("utf-8"),
    )
    correct_password = secrets.compare_digest(
        credentials.password.encode("utf-8"),
        VALID_PASSWORD.encode("utf-8"),
    )

    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


@app.get("/login")
def login(username: str = Depends(verify_credentials)):
    """Возвращает секретное сообщение при корректных учётных данных."""
    return {"message": "You got my secret, welcome"}
