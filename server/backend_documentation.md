# Backend Documentation — FastAPI Server

> **Стек:** Python · FastAPI · SQLAlchemy · SQLite · Passlib (bcrypt)

---

## Содержание

1. [Обзор проекта](#1-обзор-проекта)
2. [Текущая vs. рекомендуемая архитектура](#2-текущая-vs-рекомендуемая-архитектура)
3. [Описание слоёв архитектуры](#3-описание-слоёв-архитектуры)
4. [Модели базы данных](#4-модели-базы-данных)
5. [Схемы (Pydantic)](#5-схемы-pydantic)
6. [API Endpoints](#6-api-endpoints)
7. [Аутентификация и безопасность](#7-аутентификация-и-безопасность)
8. [Работа с файлами](#8-работа-с-файлами)
9. [Коды ответов](#9-коды-ответов)
10. [Зависимости](#10-зависимости)

---

## 1. Обзор проекта

Сервер реализует REST API для мобильного приложения. Основные функциональные блоки:

- **Аутентификация** — регистрация и вход пользователей с хешированием паролей
- **Управление профилем** — обновление данных, аватара и типа пользователя
- **Мессенджер** — отправка сообщений и получение истории переписки
- **Медиафайлы** — загрузка файлов на сервер и получение их метаданных

**База данных:** SQLite (`main.db`) через SQLAlchemy ORM  
**Сервер:** FastAPI с автоматической документацией на `/docs`  
**Статика:** файлы отдаются по пути `/static/{file_type}/{filename}`

---

## 2. Текущая vs. Рекомендуемая архитектура

### Текущая структура (плоская, не масштабируемая)

```
project/
├── main.py        # ВСЯ бизнес-логика, ВСЕ роуты — всё в одном файле
├── models.py      # SQLAlchemy модели
├── schemas.py     # Pydantic схемы
├── auth.py        # Хелперы паролей
├── database.py    # Подключение к БД
└── uploads/       # Загруженные файлы
```

**Проблемы:**
- `main.py` — god-object: роуты, логика, работа с БД перемешаны
- Нет разделения ответственности — невозможно тестировать логику отдельно
- При росте проекта файл станет неуправляемым
- Дублирование паттернов доступа к БД в каждом роуте

---

### Рекомендуемая структура (слоистая архитектура)

```
project/
│
├── app/
│   ├── __init__.py
│   │
│   ├── api/                        # Слой транспорта (HTTP)
│   │   ├── __init__.py
│   │   ├── dependencies.py         # get_db и другие FastAPI Depends
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── auth.py             # POST /login, POST /register
│   │       ├── users.py            # POST /updateUserType, /updateUserData, /updateAvatar
│   │       ├── messages.py         # POST /sendMessage, GET /getHistory, GET /getMessages
│   │       └── files.py            # POST /uploadFile, GET /getFile/{filename}
│   │
│   ├── services/                   # Слой бизнес-логики
│   │   ├── __init__.py
│   │   ├── auth_service.py         # register(), login() — вся логика регистрации/входа
│   │   ├── user_service.py         # update_type(), update_data(), update_avatar()
│   │   ├── message_service.py      # send(), get_history(), get_all_with_users()
│   │   └── file_service.py         # upload(), get_by_filename()
│   │
│   ├── repositories/               # Слой доступа к данным (только CRUD)
│   │   ├── __init__.py
│   │   ├── user_repository.py      # get_by_email(), get_by_username(), create(), update()
│   │   ├── message_repository.py   # create(), get_conversation(), get_all_for_user()
│   │   └── media_repository.py     # create(), get_by_filename()
│   │
│   ├── models/                     # SQLAlchemy ORM модели
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── message.py
│   │   └── media_file.py
│   │
│   ├── schemas/                    # Pydantic схемы (Request / Response)
│   │   ├── __init__.py
│   │   ├── user.py                 # UserCreate, UserLogin, UserUpdatedData, UserOut
│   │   ├── message.py              # MessageCreate, MessageOut
│   │   └── media_file.py           # MediaFileOut
│   │
│   └── core/                       # Конфигурация и инфраструктура
│       ├── __init__.py
│       ├── config.py               # Settings (DATABASE_URL, UPLOAD_DIR, BASE_URL и т.д.)
│       ├── database.py             # engine, SessionLocal, Base
│       └── security.py             # hash_password(), verify_password()
│
├── uploads/                        # Загруженные файлы (по типам)
│   ├── avatar/
│   └── document/
│
├── main.py                         # Точка входа: создаёт app, подключает роутеры
├── requirements.txt
└── README.md
```

### Принцип взаимодействия слоёв

```
HTTP Request
     │
     ▼
 [api/routes]          ← принимает запрос, валидирует схему, возвращает ответ
     │
     ▼
 [services]            ← бизнес-логика: проверки, трансформации, оркестрация
     │
     ▼
 [repositories]        ← только запросы к БД, без логики
     │
     ▼
 [models / database]   ← SQLAlchemy ORM + SQLite
```

**Правило:** каждый слой знает только о слое ниже. Роуты не ходят напрямую в БД.

---

## 3. Описание слоёв архитектуры

### `core/config.py` — конфигурация
Хранит все настройки приложения. Вместо хардкода строк по всему коду:
```python
class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./main.db"
    UPLOAD_DIR: Path = Path("uploads")
    BASE_URL: str = "http://45.150.36.29:8000"

settings = Settings()
```

### `core/database.py` — подключение к БД
Инициализация `engine`, `SessionLocal`, `Base`. Функция `get_db()` живёт в `api/dependencies.py`.

### `core/security.py` — безопасность
Функции `hash_password()` и `verify_password()` (текущий `auth.py`).

### `repositories/` — доступ к данным
Каждый репозиторий принимает `db: Session` и выполняет **только** SQL-операции. Нет проверок бизнес-логики.

```python
# Пример: user_repository.py
class UserRepository:
    def get_by_email(self, db: Session, email: str) -> User | None: ...
    def get_by_username(self, db: Session, username: str) -> User | None: ...
    def create(self, db: Session, data: dict) -> User: ...
    def update(self, db: Session, user: User, data: dict) -> User: ...
```

### `services/` — бизнес-логика
Сервисы оркестрируют репозитории, принимают решения и возвращают готовые данные.

```python
# Пример: auth_service.py
class AuthService:
    def register(self, db: Session, user_data: UserCreate) -> dict:
        if self.user_repo.get_by_email(db, user_data.email):
            return {"response": -11, "message": "Email already exists"}
        # ... создание пользователя
```

### `api/routes/` — роуты
Тонкий слой: принять → передать в сервис → вернуть ответ.

```python
# Пример: auth.py
@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    return auth_service.login(db, user)
```

---

## 4. Модели базы данных

### `User` — таблица `users`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | Integer PK | Уникальный идентификатор |
| `email` | String UNIQUE | Email пользователя |
| `username` | String UNIQUE | Логин пользователя |
| `hashed_password` | String | Bcrypt-хеш пароля |
| `usertype` | String | Тип пользователя (роль) |
| `userInfoName` | String | Имя |
| `userInfoSurname` | String | Фамилия |
| `userInfoAvatar` | String | URL аватара |
| `userStatProjects` | Integer | Кол-во проектов |
| `userStatTasks` | Integer | Кол-во задач |
| `userStatOntime` | Double | Процент выполнения в срок |
| `userCurrentEarnings` | Integer | Текущий заработок |
| `userAllTimeEarnings` | Integer | Заработок за всё время |

### `Messages` — таблица `messages`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | Integer PK | Уникальный идентификатор |
| `textMessage` | String | Текст сообщения |
| `fromWho` | String | Username отправителя |
| `toWho` | String | Username получателя |
| `timeMessage` | String | Время отправки (строка) |

### `MediaFile` — таблица `media_files`

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | Integer PK | Уникальный идентификатор |
| `filename` | String UNIQUE | Имя файла на диске |
| `owner` | String | Username владельца |
| `file_type` | String | Тип файла (avatar, document и т.д.) |
| `url` | String | Публичный URL файла |
| `uploaded_at` | String | ISO-дата загрузки |

---

## 5. Схемы (Pydantic)

### `UserCreate` — регистрация
```
email, username, password, usertype,
userInfoName, userInfoSurname, userInfoAvatar,
userStatProjects, userStatTasks, userStatOntime,
userCurrentEarnings, userAllTimeEarnings
```

### `UserLogin` — вход
```
username, password
```

### `UserUpdatedData` — обновление данных профиля
```
email, username, password, userInfoName, userInfoSurname
```

### `MessageCreate` — отправка сообщения
```
textMessage, fromWho, toWho, timeMessage
```

### `MediaFileOut` — метаданные файла (ответ)
```
filename, owner, file_type, url, uploaded_at
```

---

## 6. API Endpoints

### Системный

#### `GET /test`
Проверка работоспособности сервера.

**Ответ:**
```json
{ "message": "All work" }
```

---

### Аутентификация

#### `POST /register`
Регистрация нового пользователя.

**Тело запроса:** `UserCreate`

**Ответы:**

| response | Описание |
|----------|----------|
| `1` | Пользователь успешно создан |
| `-11` | Email уже занят |
| `-12` | Username уже занят |

```json
// Успех
{
  "response": 1,
  "message": "New User created",
  "user_id": 42
}

// Ошибка
{
  "response": -11,
  "message": "User with same mail already exists",
  "user_id": 0
}
```

---

#### `POST /login`
Вход пользователя по логину и паролю.

**Тело запроса:** `UserLogin`

**Ответы:**

| response | Описание |
|----------|----------|
| `1` | Успешный вход |
| `-21` | Пользователь не найден |
| `-22` | Неверный пароль |

```json
// Успех
{
  "response": 1,
  "message": "Login successful",
  "user_id": 42,
  "email": "user@example.com",
  "hashed_password": "$2b$12$...",
  "usertype": "worker",
  "userInfoName": "Иван",
  "userInfoSurname": "Иванов",
  "userInfoAvatar": "http://..."
}
```

> ⚠️ **Замечание по безопасности:** `hashed_password` не должен возвращаться клиенту. В рекомендуемой архитектуре этого поля нет в `UserOut` схеме.

---

### Управление профилем

#### `POST /updateUserType`
Изменение типа (роли) пользователя.

**Query-параметры:**

| Параметр | Тип | Описание |
|----------|-----|----------|
| `user_email` | string | Email пользователя |
| `new_user_type` | string | Новый тип пользователя |

```json
// Успех
{ "response": 1, "message": "New User Type correctly uploaded" }

// Ошибка
{ "response": -1, "message": "Fail to update User Type, can't find correct user" }
```

---

#### `POST /updateUserData`
Обновление основных данных профиля (имя, фамилия, email, username, пароль).

**Query-параметр:** `last_email` (string) — текущий email для поиска пользователя  
**Тело запроса:** `UserUpdatedData`

**Логика:**
- Email обновляется только если он изменился
- Пароль обновляется только если передана непустая строка

```json
{ "response": 1, "message": "New User data correctly uploaded" }
```

---

#### `POST /updateAvatar`
Обновление URL аватара пользователя.

**Query-параметры:**

| Параметр | Тип | Описание |
|----------|-----|----------|
| `username` | string | Username пользователя |
| `new_avatar_url` | string | Новый URL аватара |

```json
{ "response": 1, "message": "New UserInfoAvatar uploaded" }
```

---

### Мессенджер

#### `POST /sendMessage`
Отправка сообщения.

**Тело запроса:** `MessageCreate`

```json
{ "response": 1, "message": "Message sent" }
```

---

#### `GET /getHistory`
Получение истории переписки между двумя пользователями.

**Query-параметры:**

| Параметр | Тип | Описание |
|----------|-----|----------|
| `fromWho` | string | Username первого участника |
| `toWho` | string | Username второго участника |

Возвращает сообщения в обоих направлениях.

```json
{
  "response": 1,
  "messages": [
    {
      "textMessage": "Привет!",
      "fromWho": "alice",
      "toWho": "bob",
      "timeMessage": "2025-05-19T10:00:00"
    }
  ]
}
```

---

#### `GET /getMessages`
Получение всех пользователей с историей переписки для текущего пользователя. Используется для отображения списка чатов.

**Query-параметр:** `currentUser` (string) — Username текущего пользователя

```json
{
  "response": 1,
  "users": [
    {
      "username": "bob",
      "userInfoName": "Боб",
      "userInfoAvatar": "http://....",
      "messageHistory": [
        {
          "textMessage": "Привет!",
          "fromWho": "alice",
          "toWho": "bob",
          "timeMessage": "2025-05-19T10:00:00"
        }
      ]
    }
  ]
}
```

---

### Файлы

#### `POST /uploadFile`
Загрузка файла на сервер. Файл сохраняется в `uploads/{file_type}/` с уникальным именем.

**Query-параметры:**

| Параметр | Тип | Описание |
|----------|-----|----------|
| `owner` | string | Username владельца |
| `file_type` | string | Тип файла (`avatar`, `document`, и т.д.) |

**Тело запроса:** `multipart/form-data` с полем `file`

**Имя файла:** `{owner}_{uuid8}.{ext}` (UUID предотвращает коллизии)

```json
{
  "response": 1,
  "url": "http://45.150.36.29:8000/static/avatar/john_a1b2c3d4.png",
  "filename": "john_a1b2c3d4.png"
}
```

---

#### `GET /getFile/{filename}`
Получение метаданных файла по имени.

**Path-параметр:** `filename` — имя файла

**Ответ:** `MediaFileOut`

```json
{
  "filename": "john_a1b2c3d4.png",
  "owner": "john",
  "file_type": "avatar",
  "url": "http://45.150.36.29:8000/static/avatar/john_a1b2c3d4.png",
  "uploaded_at": "2025-05-19T10:00:00.000000"
}
```

---

## 7. Аутентификация и безопасность

**Хеширование паролей:** bcrypt через `passlib`

```python
# Хеширование при регистрации
hashed = hash_password(plain_password)

# Проверка при входе
is_valid = verify_password(plain_password, hashed_password)
```

### Текущие уязвимости и рекомендации

| Проблема | Рекомендация |
|----------|--------------|
| `hashed_password` возвращается в `/login` | Убрать из ответа — создать `UserOut` схему без этого поля |
| Нет JWT-токенов | Добавить `python-jose` + `OAuth2PasswordBearer` для stateless-аутентификации |
| Query-параметры для изменяющих операций | Использовать тело запроса (POST/PUT body) вместо query params для чувствительных данных |
| Нет авторизации на эндпоинтах | Добавить проверку `current_user` через Depends, чтобы нельзя было менять данные чужого профиля |
| Base URL захардкожен | Вынести в `config.py` / переменную окружения |

---

## 8. Работа с файлами

**Хранилище:** локальная файловая система  
**Структура директорий:**
```
uploads/
├── avatar/
│   └── john_a1b2c3d4.png
└── document/
    └── alice_ff00ab12.pdf
```

**Публичный доступ:** через `/static/{file_type}/{filename}` (StaticFiles middleware)

**Генерация имён:**
```python
filename = f"{owner}_{uuid.uuid4().hex[:8]}.{ext}"
```

---

## 9. Коды ответов

Все ответы содержат поле `response`:

| Код | Значение |
|-----|----------|
| `1` | Успех |
| `-1` | Общая ошибка (пользователь не найден) |
| `-11` | Email уже занят |
| `-12` | Username уже занят |
| `-21` | Пользователь не найден при логине |
| `-22` | Неверный пароль |

---

## 10. Зависимости

```
fastapi
uvicorn
sqlalchemy
passlib[bcrypt]
python-multipart    # для UploadFile
```

**Запуск сервера:**
```bash
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Документация API (автогенерация FastAPI):**
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
