# Аутентификация и управление пользователями

## Обзор

Система аутентификации построена на JWT (JSON Web Tokens) через библиотеку `djangorestframework-simplejwt`. Реализованы два приложения:

- **`apps.auth`** — регистрация, вход, обновление токена, выход
- **`apps.users`** — профиль, список пользователей, управление (админ)

## Архитектура токенов

```
Клиент                          Сервер
  │                               │
  │  POST /api/auth/login/        │
  │  {username, password}         │
  │──────────────────────────────►│
  │                               │  Проверяет credentials
  │  {access, refresh}            │
  │◄──────────────────────────────│
  │                               │
  │  GET /api/users/me/           │
  │  Authorization: Bearer <access>│
  │──────────────────────────────►│
  │                               │  Валидирует access token
  │  {id, username, email, ...}   │
  │◄──────────────────────────────│
  │                               │
  │  POST /api/auth/refresh/      │  Когда access истёк (через 1 час)
  │  {refresh}                    │
  │──────────────────────────────►│
  │                               │  Выдаёт новый access + новый refresh
  │  {access, refresh}            │  Старый refresh попадает в blacklist
  │◄──────────────────────────────│
```

**Параметры токенов** (настройки в `config/settings/base.py`):

| Параметр | Значение | Описание |
|---|---|---|
| Access token lifetime | 1 час | Время жизни access token |
| Refresh token lifetime | 7 дней | Время жизни refresh token |
| Rotate refresh tokens | Да | При refresh выдаётся новый refresh token |
| Blacklist after rotation | Да | Старый refresh token инвалидируется |

## Роли пользователей

| Роль | Значение в БД | Описание |
|---|---|---|
| Гость | — | Неавторизованный пользователь, доступ только к публичным endpoint'ам |
| Студент | `student` | Роль по умолчанию при регистрации |
| Администратор | `admin` | Полный доступ, управление пользователями и контентом |

Роль хранится в поле `User.role`. Создать администратора можно через:

```bash
python manage.py createsuperuser
# или в Django shell:
user.role = "admin"
user.save(update_fields=["role"])
```

## API endpoints

### POST /api/auth/register/

Регистрация нового пользователя. Доступно всем. После регистрации автоматически возвращаются JWT-токены (auto-login).

**Запрос:**
```json
{
    "username": "ivan",
    "email": "ivan@example.com",
    "password": "MyStr0ngPass!",
    "password2": "MyStr0ngPass!",
    "first_name": "Иван",
    "last_name": "Петров"
}
```

| Поле | Обязательное | Описание |
|---|---|---|
| username | Да | Уникальное имя пользователя |
| email | Да | Уникальный email |
| password | Да | Пароль (проходит Django validators) |
| password2 | Да | Подтверждение пароля |
| first_name | Нет | Имя |
| last_name | Нет | Фамилия |

**Успешный ответ (201):**
```json
{
    "detail": "Пользователь успешно зарегистрирован.",
    "user": {
        "id": 1,
        "username": "ivan",
        "email": "ivan@example.com",
        "role": "student"
    },
    "access": "eyJhbGciOiJIUzI1NiIs...",
    "refresh": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Ошибки валидации (400):**

- Пароли не совпадают → `{"password": ["Пароли не совпадают."]}`
- Email занят → `{"email": ["Пользователь с таким email уже существует."]}`
- Слабый пароль → ошибки Django password validators (мин. 8 символов, не целиком цифры, не слишком простой)
- Username занят → `{"username": ["Пользователь с таким именем уже существует."]}`

---

### POST /api/auth/login/

Вход в систему. Стандартный `TokenObtainPairView` из simplejwt.

**Запрос:**
```json
{
    "username": "ivan",
    "password": "MyStr0ngPass!"
}
```

**Успешный ответ (200):**
```json
{
    "access": "eyJhbGciOiJIUzI1NiIs...",
    "refresh": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Ошибка (401):**
```json
{
    "detail": "No active account found with the given credentials"
}
```

---

### POST /api/auth/refresh/

Обновление access token по refresh token. Стандартный `TokenRefreshView` из simplejwt.

Так как включена ротация (`ROTATE_REFRESH_TOKENS: True`), при каждом refresh выдаётся **новый** refresh token, а старый попадает в blacklist. Фронтенд должен сохранять оба новых токена.

**Запрос:**
```json
{
    "refresh": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Успешный ответ (200):**
```json
{
    "access": "eyJhbGciOiJIUzI1NiIs...",
    "refresh": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Ошибка (401):** если refresh token истёк, уже использован или в blacklist.

---

### POST /api/auth/logout/

Выход из системы. Требует авторизации. Добавляет refresh token в blacklist — после этого обновить access через данный refresh невозможно.

**Заголовок:** `Authorization: Bearer <access_token>`

**Запрос:**
```json
{
    "refresh": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Успешный ответ (200):**
```json
{
    "detail": "Вы успешно вышли из системы."
}
```

**Ошибки:**

- Нет refresh в body (400) → `{"detail": "Refresh token обязателен."}`
- Невалидный refresh (400) → `{"detail": "Недействительный токен."}`
- Нет авторизации (401)

---

### GET /api/users/me/

Профиль текущего пользователя. Требует авторизации.

**Заголовок:** `Authorization: Bearer <access_token>`

**Ответ (200):**
```json
{
    "id": 1,
    "username": "ivan",
    "email": "ivan@example.com",
    "first_name": "Иван",
    "last_name": "Петров",
    "role": "student",
    "avatar": null,
    "bio": "",
    "is_active": true,
    "date_joined": "2026-02-13T12:00:00Z"
}
```

---

### PUT/PATCH /api/users/me/

Обновление профиля текущего пользователя. Оба метода работают как partial update.

**Заголовок:** `Authorization: Bearer <access_token>`

**Запрос:**
```json
{
    "bio": "Учусь программировать на Python",
    "first_name": "Иван"
}
```

**Доступные для редактирования поля:** `email`, `first_name`, `last_name`, `avatar`, `bio`.

Поля `username`, `role`, `id`, `date_joined` — изменить нельзя (игнорируются).

**Ответ (200):** полный профиль пользователя (как GET /api/users/me/).

---

### GET /api/users/ — только админ

Список всех активных пользователей с пагинацией.

**Заголовок:** `Authorization: Bearer <admin_access_token>`

**Ответ (200):**
```json
{
    "count": 42,
    "next": "http://localhost:8000/api/users/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "username": "ivan",
            "email": "ivan@example.com",
            "role": "student",
            "avatar": null,
            "is_active": true,
            "date_joined": "2026-02-13T12:00:00Z"
        }
    ]
}
```

Неактивные пользователи (`is_active=False`) исключаются из выдачи.

**Ошибки:** 401 (нет токена), 403 (не админ).

---

### GET /api/users/{id}/ — только админ

Детальный профиль пользователя по ID.

**Ответ (200):** полный профиль (как GET /api/users/me/).

---

### DELETE /api/users/{id}/ — только админ

Удаление пользователя.

**Ответ:** 204 No Content.

## Permissions

Три класса в `apps/users/permissions.py`, доступны для использования в других приложениях:

| Класс | Логика |
|---|---|
| `IsAdmin` | Только пользователь с `role="admin"` |
| `IsAdminOrReadOnly` | GET/HEAD/OPTIONS — всем, запись — только админу |
| `IsOwnerOrAdmin` | Object-level: сам пользователь или админ |

Пример использования в другом приложении:

```python
from apps.users.permissions import IsAdminOrReadOnly

class CourseViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminOrReadOnly]
```

## Матрица доступа

| Endpoint | Гость | Студент | Админ |
|---|---|---|---|
| POST /api/auth/register/ | + | + | + |
| POST /api/auth/login/ | + | + | + |
| POST /api/auth/refresh/ | + | + | + |
| POST /api/auth/logout/ | — | + | + |
| GET /api/users/me/ | — | + | + |
| PUT /api/users/me/ | — | + | + |
| GET /api/users/ | — | — | + |
| GET /api/users/{id}/ | — | — | + |
| DELETE /api/users/{id}/ | — | — | + |

## Структура файлов

```
backend/
├── config/settings/base.py          # JWT и DRF настройки
├── apps/
│   ├── auth/
│   │   ├── apps.py                  # AuthConfig (label="app_auth")
│   │   ├── serializers.py           # RegisterSerializer
│   │   ├── views.py                 # RegisterView, LogoutView
│   │   └── urls.py                  # register/, login/, refresh/, logout/
│   └── users/
│       ├── models.py                # User (AbstractUser + role, avatar, bio)
│       ├── serializers.py           # UserShort/List/Detail/UpdateSerializer
│       ├── views.py                 # UserViewSet + @action me
│       ├── permissions.py           # IsAdmin, IsAdminOrReadOnly, IsOwnerOrAdmin
│       └── urls.py                  # Router → UserViewSet
└── tests/
    ├── auth/test_views.py           # 17 тестов (register, login, refresh, logout)
    └── users/test_views.py          # 13 тестов (me, list, retrieve, delete, permissions)
```

## Использование токенов на фронтенде

Рекомендуемый flow для интеграции:

1. **Хранение** — access и refresh в памяти (state/context), refresh дополнительно в httpOnly cookie или localStorage
2. **Запросы** — заголовок `Authorization: Bearer <access_token>` к каждому защищённому endpoint'у
3. **Обновление** — при получении 401 отправить POST /api/auth/refresh/ с refresh token, сохранить новые оба токена, повторить исходный запрос
4. **Выход** — POST /api/auth/logout/ с refresh token, очистить оба токена на клиенте

## Тесты

30 тестов покрывают все endpoint'ы и сценарии доступа:

```bash
# Запуск тестов аутентификации
python manage.py test tests.auth tests.users -v2
```
