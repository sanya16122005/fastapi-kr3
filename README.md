# Контрольная работа №3 — Технологии разработки серверных приложений

FastAPI: аутентификация, авторизация, работа с БД.

## Структура

```
fastapi-kr3/
├── task_6_1/   Basic Auth /login
├── task_6_2/   + регистрация и хеширование (bcrypt)
├── task_6_3/   управление /docs (DEV/PROD)
├── task_6_4/   JWT-аутентификация
├── task_6_5/   JWT + регистрация + rate limit (slowapi)
├── task_7_1/   RBAC (admin / user / guest)
├── task_8_1/   SQLite + POST /register
└── task_8_2/   CRUD Todo (SQLite, raw SQL)
```

## Общая инструкция запуска

Каждое задание — самостоятельный мини-проект со своим `requirements.txt`
и `README.md`. Заходим в папку, ставим зависимости, запускаем uvicorn:

```bash
cd task_6_1
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload
```

## Открытие в VS Code

```bash
code .
```

Рекомендуемые расширения VS Code:
- **Python** (Microsoft)
- **Pylance**
- **Thunder Client** или **REST Client** — для тестов вместо `curl`
- **SQLite Viewer** — для заданий 8.x

В VS Code выберите интерпретатор `.venv` (через `Ctrl+Shift+P` → `Python: Select Interpreter`).
