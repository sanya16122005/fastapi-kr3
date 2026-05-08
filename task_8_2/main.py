"""
Задание 8.2
CRUD-приложение Todo на FastAPI + SQLite (raw SQL).
"""
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

from database import get_db_connection, init_db

init_db()

app = FastAPI(title="KR3 - Task 8.2: Todo CRUD")


# ---------- Модели ----------
class TodoCreate(BaseModel):
    title: str
    description: str = ""


class TodoUpdate(BaseModel):
    title: str
    description: str
    completed: bool


class Todo(BaseModel):
    id: int
    title: str
    description: str
    completed: bool


def row_to_todo(row) -> Todo:
    return Todo(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
    )


# ---------- Эндпоинты ----------
@app.post("/todos", response_model=Todo, status_code=status.HTTP_201_CREATED)
def create_todo(payload: TodoCreate):
    conn = get_db_connection()
    try:
        cur = conn.execute(
            "INSERT INTO todos (title, description, completed) VALUES (?, ?, 0)",
            (payload.title, payload.description),
        )
        conn.commit()
        new_id = cur.lastrowid
        row = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (new_id,)
        ).fetchone()
    finally:
        conn.close()
    return row_to_todo(row)


@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int):
    conn = get_db_connection()
    try:
        row = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return row_to_todo(row)


@app.get("/todos", response_model=list[Todo])
def list_todos():
    conn = get_db_connection()
    try:
        rows = conn.execute("SELECT * FROM todos ORDER BY id").fetchall()
    finally:
        conn.close()
    return [row_to_todo(r) for r in rows]


@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, payload: TodoUpdate):
    conn = get_db_connection()
    try:
        existing = conn.execute(
            "SELECT id FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Todo not found")
        conn.execute(
            "UPDATE todos SET title = ?, description = ?, completed = ? WHERE id = ?",
            (
                payload.title,
                payload.description,
                int(payload.completed),
                todo_id,
            ),
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
    finally:
        conn.close()
    return row_to_todo(row)


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    conn = get_db_connection()
    try:
        existing = conn.execute(
            "SELECT id FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Todo not found")
        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        conn.commit()
    finally:
        conn.close()
    return {"message": f"Todo {todo_id} deleted successfully"}
