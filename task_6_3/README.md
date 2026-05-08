# Задание 6.3 — Управление документацией DEV/PROD

Расширение 6.2: документация защищается Basic Auth в DEV и полностью
скрывается в PROD (404 для `/docs`, `/openapi.json`, `/redoc`).

## Конфигурация

Скопируйте `.env.example` в `.env` и при необходимости измените значения:

```bash
cp .env.example .env
```

Переменные:
- `MODE` — `DEV` или `PROD`. Любое другое значение → ошибка при старте.
- `DOCS_USER`, `DOCS_PASSWORD` — учётные данные для входа в `/docs` (только DEV).

## Запуск

```bash
pip install -r requirements.txt

# DEV
MODE=DEV uvicorn main:app --reload
# Windows PowerShell:  $env:MODE="DEV"; uvicorn main:app --reload

# PROD
MODE=PROD uvicorn main:app --reload
```

## Тестирование

### DEV-режим

```bash
# Без логина → 401
curl -i http://localhost:8000/docs

# С правильным логином → 200, отдаётся Swagger UI
curl -u docs_admin:docs_secret http://localhost:8000/docs

# /openapi.json под той же защитой
curl -u docs_admin:docs_secret http://localhost:8000/openapi.json

# /redoc — 404 (скрыт даже в DEV)
curl -i http://localhost:8000/redoc
```

### PROD-режим

```bash
curl -i http://localhost:8000/docs         # 404
curl -i http://localhost:8000/openapi.json # 404
curl -i http://localhost:8000/redoc        # 404
```

### Доменные эндпоинты (работают в любом режиме)

```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"pwd"}' \
  http://localhost:8000/register

curl -u alice:pwd http://localhost:8000/login
```
