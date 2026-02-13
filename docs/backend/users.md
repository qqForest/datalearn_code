# Управление пользователями (API)

Документация по API управления пользователями: получение списка, получение и обновление пользователя по ID, фильтрация, права доступа.

---

## Обзор

Приложение **`apps.users`** предоставляет:

- **Текущий профиль** — GET/PUT/PATCH `/api/users/me/` (любой авторизованный пользователь).
- **Список пользователей** — GET `/api/users/` (только админ), с фильтрами по роли и поиску.
- **Пользователь по ID** — GET `/api/users/:id/` (только админ).
- **Обновление по ID** — PUT/PATCH `/api/users/:id/` (админ или владелец профиля).
- **Удаление по ID** — DELETE `/api/users/:id/` (админ или владелец).

Создание пользователей через API **запрещено**: регистрация только через `POST /api/auth/register/`.

---

## Матрица доступа

| Endpoint | Гость | Студент (свой профиль) | Студент (чужой) | Админ |
|----------|-------|------------------------|-----------------|-------|
| GET /api/users/me/ | 401 | 200 | — | 200 |
| PUT/PATCH /api/users/me/ | 401 | 200 | — | 200 |
| GET /api/users/ | 401 | 403 | 403 | 200 |
| GET /api/users/:id/ | 401 | 403 | 403 | 200 |
| PUT/PATCH /api/users/:id/ | 401 | 200 (только свой) | 403 | 200 |
| DELETE /api/users/:id/ | 401 | 204 (только свой) | 403 | 204 |
| POST /api/users/ | — | 405 | 405 | 405 |

---

## API endpoints

### GET /api/users/me/

Текущий профиль авторизованного пользователя.

**Права:** любой авторизованный пользователь.

**Запрос:** без тела. Заголовок `Authorization: Bearer <access_token>`.

**Ответ 200:**
```json
{
    "id": 1,
    "username": "student",
    "email": "student@example.com",
    "first_name": "",
    "last_name": "",
    "role": "student",
    "avatar": null,
    "bio": "О себе",
    "is_active": true,
    "date_joined": "2026-02-13T12:00:00Z"
}
```

**Ответ 401:** не передан или невалидный токен.

---

### PUT /api/users/me/ и PATCH /api/users/me/

Обновление своего профиля. PUT — полная замена переданных полей, PATCH — частичное обновление.

**Права:** любой авторизованный пользователь.

**Доступные поля:** `email`, `first_name`, `last_name`, `avatar`, `bio`. Поле `role` в запросе **игнорируется** (нельзя повысить себя до админа).

**Запрос (PATCH):**
```json
{
    "bio": "Новое описание",
    "first_name": "Иван"
}
```

**Ответ 200:** объект профиля (как в GET /api/users/me/) с обновлёнными данными.

**Ответ 400:** ошибки валидации. **Ответ 401:** не авторизован.

---

### GET /api/users/

Список пользователей с пагинацией и фильтрами. В списке только активные пользователи (`is_active=True`).

**Права:** только админ.

**Query-параметры:**

| Параметр | Тип | Описание |
|----------|-----|----------|
| role | string | Фильтр по роли: `student` или `admin`. |
| search | string | Поиск по подстроке в `username` и `email` (без учёта регистра). |
| page | int | Номер страницы (при включённой пагинации). |
| page_size | int | Размер страницы (если поддерживается настройкой). |

**Пример:** `GET /api/users/?role=student&search=ivan`

**Ответ 200:**
```json
{
    "count": 42,
    "next": "http://example.com/api/users/?page=2",
    "previous": null,
    "results": [
        {
            "id": 2,
            "username": "student1",
            "email": "student1@example.com",
            "role": "student",
            "avatar": null,
            "is_active": true,
            "date_joined": "2026-02-13T12:00:00Z"
        }
    ]
}
```

**Ответ 401:** не авторизован. **Ответ 403:** не админ.

---

### GET /api/users/:id/

Получение пользователя по ID.

**Права:** только админ.

**Ответ 200:** объект пользователя в формате детального профиля (как в GET /api/users/me/), включая `username`, `email`, `first_name`, `last_name`, `role`, `avatar`, `bio`, `is_active`, `date_joined`.

**Ответ 401:** не авторизован. **Ответ 403:** не админ. **Ответ 404:** пользователь не найден или неактивен.

---

### PUT /api/users/:id/ и PATCH /api/users/:id/

Обновление пользователя по ID.

**Права:** админ может редактировать любого пользователя; студент — только свой профиль (когда `:id` совпадает с текущим пользователем).

**Какие поля можно менять:**

- **Владелец профиля (редактирует себя):** только `email`, `first_name`, `last_name`, `avatar`, `bio`. Поля `role` и `is_active` в запросе игнорируются.
- **Админ (редактирует другого пользователя):** те же поля плюс `role` и `is_active`.

**Запрос от админа (PATCH другого пользователя):**
```json
{
    "role": "admin",
    "is_active": false,
    "bio": "Заблокирован"
}
```

**Ответ 200:** объект пользователя с обновлёнными данными.

**Ответ 400:** ошибки валидации. **Ответ 401:** не авторизован. **Ответ 403:** недостаточно прав (например, студент правит чужой профиль). **Ответ 404:** пользователь не найден.

---

### DELETE /api/users/:id/

Удаление (деактивация) пользователя. В реализации через ModelViewSet объект удаляется из БД; при необходимости можно заменить на мягкое удаление (`is_active=False`).

**Права:** админ может удалить любого; студент — только себя.

**Ответ 204:** успешное удаление. **Ответ 401, 403, 404:** как у PUT/PATCH.

---

### POST /api/users/

**Создание пользователей через API отключено.**

**Ответ 405 Method Not Allowed:**
```json
{
    "detail": "Метод не разрешён. Используйте POST /api/auth/register/."
}
```

Новых пользователей нужно создавать только через регистрацию: `POST /api/auth/register/`.

---

## Сериализаторы

| Сериализатор | Назначение | Поля |
|--------------|------------|------|
| UserShortSerializer | Вложенные ссылки (автор, и т.д.) | id, username, avatar |
| UserListSerializer | Список GET /api/users/ | id, username, email, role, avatar, is_active, date_joined |
| UserDetailSerializer | Детальный профиль (GET me, GET :id, ответ после update) | id, username, email, first_name, last_name, role, avatar, bio, is_active, date_joined |
| UserUpdateSerializer | Обновление своего профиля (me, владелец по :id) | email, first_name, last_name, avatar, bio |
| UserAdminUpdateSerializer | Обновление другого пользователя админом | email, first_name, last_name, avatar, bio, role, is_active |

Выбор между `UserUpdateSerializer` и `UserAdminUpdateSerializer` при PUT/PATCH по `:id` выполняется во ViewSet: если запрос от админа и редактируется не сам себя — используется `UserAdminUpdateSerializer`.

---

## Фильтрация списка (UserFilter)

Файл: `apps/users/filters.py`.

| Поле фильтра | Тип | Описание |
|--------------|-----|----------|
| role | ChoiceFilter | Точное совпадение: `student` или `admin` (значения из `User.ROLE_CHOICES`). |
| search | CharFilter (method) | Поиск по подстроке в полях `username` и `email` (lookup `icontains`). |

Примеры:

- `GET /api/users/?role=student` — только студенты.
- `GET /api/users/?search=ivan` — пользователи, у которых в username или email встречается «ivan».

---

## Права (permissions)

| Класс | Файл | Логика |
|-------|------|--------|
| IsAdmin | apps/users/permissions.py | Доступ только если `request.user.is_authenticated` и `request.user.role == "admin"`. |
| IsOwnerOrAdmin | apps/users/permissions.py | Объект доступен, если это текущий пользователь или текущий пользователь — админ. |

В `UserViewSet`:

- `list`, `retrieve` — только `IsAdmin`.
- `update`, `partial_update`, `destroy` — только `IsOwnerOrAdmin`.
- `me` — `IsAuthenticated` (фактически только свой профиль).

---

## Структура файлов

```
backend/apps/users/
├── models.py          # User (AbstractUser), role, avatar, bio
├── serializers.py     # UserShort, UserList, UserDetail, UserUpdate, UserAdminUpdate
├── views.py           # UserViewSet (list, retrieve, update, partial_update, destroy, me, create→405)
├── urls.py            # Router: users, basename="user"
├── permissions.py    # IsAdmin, IsOwnerOrAdmin
├── filters.py         # UserFilter (role, search)
└── admin.py           # Регистрация в Django Admin (если есть)
```

Роутинг: в `config/urls.py` подключён `path("api/", include("apps.users.urls"))`, поэтому базовый префикс — `/api/users/`.

---

## Связанная документация

- [Аутентификация (auth.md)](auth.md) — регистрация, логин, JWT, refresh, logout.
- [ARCHITECTURE.md](../../ARCHITECTURE.md) — общая схема API и моделей.
