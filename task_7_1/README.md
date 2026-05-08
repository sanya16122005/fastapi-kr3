# Задание 7.1 — RBAC (Role-Based Access Control)

JWT + три роли: `admin`, `user`, `guest`. Роль зашита в `payload` токена.

| Роль  | Разрешения        |
|-------|-------------------|
| admin | C / R / U / D     |
| user  | R / U             |
| guest | R                 |

## Запуск

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## Сценарий теста

```bash
# Регистрация admin
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"root","password":"pwd","role":"admin"}' \
  http://localhost:8000/register

# Регистрация user
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"pwd","role":"user"}' \
  http://localhost:8000/register

# Регистрация guest
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"bob","password":"pwd","role":"guest"}' \
  http://localhost:8000/register

# Логин admin → token
ADMIN=$(curl -s -X POST -H "Content-Type: application/json" \
  -d '{"username":"root","password":"pwd"}' \
  http://localhost:8000/login | jq -r .access_token)

USER=$(curl -s -X POST -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"pwd"}' \
  http://localhost:8000/login | jq -r .access_token)

GUEST=$(curl -s -X POST -H "Content-Type: application/json" \
  -d '{"username":"bob","password":"pwd"}' \
  http://localhost:8000/login | jq -r .access_token)

# /protected_resource доступен admin и user
curl -H "Authorization: Bearer $ADMIN" http://localhost:8000/protected_resource
curl -H "Authorization: Bearer $USER"  http://localhost:8000/protected_resource
# guest → 403
curl -i -H "Authorization: Bearer $GUEST" http://localhost:8000/protected_resource

# admin создаёт ресурс
curl -X POST -H "Authorization: Bearer $ADMIN" \
  -H "Content-Type: application/json" \
  -d '{"name":"first"}' \
  http://localhost:8000/resources

# user пытается создать → 403
curl -i -X POST -H "Authorization: Bearer $USER" \
  -H "Content-Type: application/json" \
  -d '{"name":"x"}' \
  http://localhost:8000/resources

# guest читает список — OK
curl -H "Authorization: Bearer $GUEST" http://localhost:8000/resources

# user удаляет → 403
curl -i -X DELETE -H "Authorization: Bearer $USER" \
  http://localhost:8000/resources/1
```

## Архитектура

- `Role` (Enum) — три фиксированные роли.
- `require_roles(*roles)` — фабрика зависимостей: проверяет JWT и сверяет роль.
- Применяется к каждому защищённому эндпоинту через `Depends(require_roles(...))`.
