# Задание 6.4 — JWT аутентификация

`POST /login` выдаёт JWT, `GET /protected_resource` требует валидный токен
в заголовке `Authorization: Bearer ...`.

## Запуск

```bash
pip install -r requirements.txt
cp .env.example .env   # отредактируйте JWT_SECRET
uvicorn main:app --reload
```

## Тестирование

```bash
# Получаем токен (authenticate_user — рандом, повторите при 401)
curl -X POST -H "Content-Type: application/json" \
  -d '{"username":"john_doe","password":"securepassword123"}' \
  http://localhost:8000/login

# Ответ 200:
# {"access_token":"eyJ...","token_type":"bearer"}

# Доступ к защищённому ресурсу
TOKEN=eyJ...
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/protected_resource

# Без токена → 401
curl -i http://localhost:8000/protected_resource

# С битым токеном → 401
curl -i -H "Authorization: Bearer not-a-real-token" \
  http://localhost:8000/protected_resource
```

## Замечания

- `authenticate_user` — заглушка через `random.choice([True, False])` по
  условию задачи. В реальном коде здесь была бы проверка по БД.
- Срок жизни токена — 30 минут.
- Алгоритм — HS256.
