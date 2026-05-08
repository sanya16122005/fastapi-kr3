"""
Задание 7.1
Role-Based Access Control (RBAC) поверх JWT-аутентификации.
Роли: admin, user, guest.
"""
import os
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Dict, List

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from passlib.context import CryptContext
from pydantic import BaseModel

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


SECRET_KEY = os.getenv("JWT_SECRET", "change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# ---------- Роли ----------
class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"


# Какие действия доступны каждой роли (для информативности)
ROLE_PERMISSIONS: Dict[Role, List[str]] = {
    Role.ADMIN: ["create", "read", "update", "delete"],
    Role.USER: ["read", "update"],
    Role.GUEST: ["read"],
}


# ---------- Модели ----------
class RegisterRequest(BaseModel):
    username: str
    password: str
    role: Role = Role.GUEST


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Хранилище ----------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# username -> {hashed_password, role}
fake_users_db: Dict[str, Dict] = {}

# Псевдо-ресурсы
fake_resources: Dict[int, Dict] = {}
_next_id = 1


# ---------- JWT ----------
def create_access_token(username: str, role: Role) -> str:
    expire = datetime.now(tz=timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    return jwt.encode(
        {"sub": username, "role": role.value, "exp": expire},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )


bearer = HTTPBearer()


class CurrentUser(BaseModel):
    username: str
    role: Role


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer),
) -> CurrentUser:
    try:
        payload = jwt.decode(creds.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    username = payload.get("sub")
    role = payload.get("role")
    if not username or role not in {r.value for r in Role}:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return CurrentUser(username=username, role=Role(role))


def require_roles(*allowed_roles: Role):
    """Фабрика зависимостей, разрешающая доступ только указанным ролям."""

    def checker(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.role.value}' is not allowed",
            )
        return user

    return checker


# ---------- Приложение ----------
app = FastAPI(title="KR3 - Task 7.1: RBAC")


@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(req: RegisterRequest):
    if req.username in fake_users_db:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="User already exists"
        )
    fake_users_db[req.username] = {
        "hashed_password": pwd_context.hash(req.password),
        "role": req.role,
    }
    return {"message": f"User '{req.username}' registered as {req.role.value}"}


@app.post("/login", response_model=TokenResponse)
def login(req: LoginRequest):
    user = fake_users_db.get(req.username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    if not pwd_context.verify(req.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Authorization failed"
        )
    return TokenResponse(
        access_token=create_access_token(req.username, user["role"])
    )


# ---------- Защищённые эндпоинты ----------
@app.get("/protected_resource")
def protected_resource(
    user: CurrentUser = Depends(require_roles(Role.ADMIN, Role.USER)),
):
    """Доступно admin и user (но не guest)."""
    return {
        "message": f"Welcome, {user.username}",
        "your_role": user.role,
        "permissions": ROLE_PERMISSIONS[user.role],
    }


# CRUD-эндпоинты ресурсов с разными ролями ---------------------------------

@app.post("/resources", status_code=status.HTTP_201_CREATED)
def create_resource(
    payload: Dict,
    user: CurrentUser = Depends(require_roles(Role.ADMIN)),
):
    """Только admin может создавать."""
    global _next_id
    resource = {"id": _next_id, "data": payload, "owner": user.username}
    fake_resources[_next_id] = resource
    _next_id += 1
    return resource


@app.get("/resources")
def list_resources(
    user: CurrentUser = Depends(
        require_roles(Role.ADMIN, Role.USER, Role.GUEST)
    ),
):
    """Чтение списка — для всех ролей."""
    return list(fake_resources.values())


@app.get("/resources/{resource_id}")
def get_resource(
    resource_id: int,
    user: CurrentUser = Depends(
        require_roles(Role.ADMIN, Role.USER, Role.GUEST)
    ),
):
    if resource_id not in fake_resources:
        raise HTTPException(status_code=404, detail="Resource not found")
    return fake_resources[resource_id]


@app.put("/resources/{resource_id}")
def update_resource(
    resource_id: int,
    payload: Dict,
    user: CurrentUser = Depends(require_roles(Role.ADMIN, Role.USER)),
):
    """admin и user могут обновлять."""
    if resource_id not in fake_resources:
        raise HTTPException(status_code=404, detail="Resource not found")
    fake_resources[resource_id]["data"] = payload
    return fake_resources[resource_id]


@app.delete("/resources/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resource(
    resource_id: int,
    user: CurrentUser = Depends(require_roles(Role.ADMIN)),
):
    """Только admin может удалять."""
    if resource_id not in fake_resources:
        raise HTTPException(status_code=404, detail="Resource not found")
    del fake_resources[resource_id]
