# Задание 6.5 — Регистрация + JWT + Rate Limit

Расширение 6.4: добавлена регистрация с проверкой 409, обновлена логика
логина (404 / 401 / 200), внедрён rate limiter через `slowapi`.

## Запуск

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## Эндпоинты

| Эндпоинт            | Метод | Лимит         | Назначение         |
|---------------------|-------|---------------|--------------------|
| `/register`         | POST  | 1/min         | Регистрация        |
| `/login`            | POST  | 5/min         | Получить JWT       |
| `/protected_resource` | GET | —             | Защищён JWT        |

## Тестирование

```bash
# Регистрация
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"qwerty123"}' \
  http://localhost:8000/register
# 201: {"message":"New user created"}

# Повторная регистрация → 409
curl -i -X POST -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"qwerty123"}' \
  http://localhost:8000/register

# Логин
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"qwerty123"}' \
  http://localhost:8000/login
# 200: {"access_token":"...","token_type":"bearer"}

# Неверный пароль → 401 "Authorization failed"
curl -i -X POST -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"wrong"}' \
  http://localhost:8000/login

# Несуществующий пользователь → 404 "User not found"
curl -i -X POST -H "Content-Type: application/json" \
  -d '{"username":"nobody","password":"x"}' \
  http://localhost:8000/login

# Защищённый ресурс
TOKEN=...   # подставьте access_token
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/protected_resource

# Превышение лимита (повторите 6+ раз подряд) → 429
```

## Замечания

- `secrets.compare_digest` применяется при поиске по username.
- `passlib[bcrypt]` для хеширования.
- `slowapi` сам отдаёт 429, кастомный handler не требуется.
