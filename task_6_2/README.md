# Задание 6.2 — Регистрация + хеширование паролей

Расширение 6.1: добавлена регистрация, bcrypt-хеши, защита от тайминг-атак.

## Запуск

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

> **Важно про bcrypt:** в `requirements.txt` зафиксирован `bcrypt==4.0.1`,
> т.к. в более новых версиях `passlib` 1.7.4 ругается на `__about__`.

## Тестирование (curl)

```bash
# Регистрация
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"user1","password":"correctpass"}' \
  http://localhost:8000/register

# Успешный логин
curl -u user1:correctpass http://localhost:8000/login

# Неверный пароль → 401 + WWW-Authenticate: Basic
curl -i -u user1:wrongpass http://localhost:8000/login

# Несуществующий пользователь → 401 + WWW-Authenticate: Basic
curl -i -u nobody:anything http://localhost:8000/login
```

## Архитектура

- `UserBase` — общий базовый класс (только `username`).
- `User` — приходит на регистрацию, содержит открытый `password`.
- `UserInDB` — то, что хранится в `fake_users_db`: только `hashed_password`.
- `CryptContext(schemes=["bcrypt"])` — генерация и проверка хеша.
- `auth_user` — зависимость, читает Basic Auth, проверяет логин через
  `secrets.compare_digest`, пароль через `pwd_context.verify`.
