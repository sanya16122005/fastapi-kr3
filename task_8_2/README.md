# Задание 8.2 — CRUD Todo (FastAPI + SQLite)

Полный CRUD для ресурса `Todo` поверх SQLite (raw SQL, без ORM).

## Запуск

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

База `todos.db` создаётся автоматически при старте.

## Схема ресурса

```json
{
  "id": 1,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "completed": false
}
```

## Эндпоинты

| Метод  | URL              | Описание                    |
|--------|------------------|-----------------------------|
| POST   | `/todos`         | Создать                     |
| GET    | `/todos`         | Список (бонус)              |
| GET    | `/todos/{id}`    | Получить по id              |
| PUT    | `/todos/{id}`    | Обновить                    |
| DELETE | `/todos/{id}`    | Удалить                     |

## Тестирование

```bash
# Создать
curl -X POST http://localhost:8000/todos \
  -H "Content-Type: application/json" \
  -d '{"title":"Buy groceries","description":"Milk, eggs, bread"}'

# Получить
curl http://localhost:8000/todos/1

# Обновить
curl -X PUT http://localhost:8000/todos/1 \
  -H "Content-Type: application/json" \
  -d '{"title":"Buy groceries","description":"+ butter","completed":true}'

# Удалить
curl -X DELETE http://localhost:8000/todos/1

# 404 при отсутствии
curl -i http://localhost:8000/todos/999
```
