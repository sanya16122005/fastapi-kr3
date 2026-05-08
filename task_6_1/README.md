# Задание 6.1 — Basic Auth `/login`

Защищённый базовой аутентификацией GET-эндпоинт `/login`.

## Установка и запуск

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload
```

## Учётные данные

- **Логин:** `admin`
- **Пароль:** `secret`

## Тестирование (curl)

```bash
# Успешная авторизация → 200 + {"message":"You got my secret, welcome"}
curl -u admin:secret http://localhost:8000/login

# Без учётных данных → 401 + WWW-Authenticate: Basic
curl -i http://localhost:8000/login

# Неверный пароль → 401 + WWW-Authenticate: Basic
curl -i -u admin:wrong http://localhost:8000/login
```

В браузере при открытии `http://localhost:8000/login` появится диалог ввода
логина и пароля. После неверного ввода диалог появится снова, поскольку сервер
шлёт заголовок `WWW-Authenticate: Basic`.
