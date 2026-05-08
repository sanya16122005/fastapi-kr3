# Задание 8.1 — SQLite + регистрация

Простой `POST /register`, сохраняющий `username` и `password` в SQLite-таблицу
`users`. Без SQLAlchemy, по синтаксису из лекции.

## Запуск

```bash
pip install -r requirements.txt

# Создать таблицу (один раз; main.py делает это автоматически тоже)
python database.py

uvicorn main:app --reload
```

## Тест

```bash
curl -X POST http://127.0.0.1:8000/register \
  -H 'Content-Type: application/json' \
  -d '{"username": "test_user", "password": "12345"}'
```

Ответ:
```json
{"message": "User registered successfully!"}
```

Проверить запись можно DB Browser for SQLite, открыв `app.db`.

## Замечания

- Таблица создаётся через `CREATE TABLE IF NOT EXISTS` — повторный запуск
  безопасен.
- Пароль хранится в открытом виде (по требованию задачи).
- `id` — `INTEGER PRIMARY KEY AUTOINCREMENT`.
