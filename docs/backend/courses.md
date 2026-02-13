# Курсы: API и функциональность

## Обзор

Реализован модуль курсов (TASKS: каталог, детальная страница, подписка, создание/редактирование админом, CRUD через API).

- **Backend:** приложение `apps.courses` — модели Course, CourseEnrollment, Tag; CRUD курсов; фильтрация; подписка на курс (enroll).
- **Frontend:** каталог с фильтрами, детальная страница с кнопкой «Записаться», админ: список курсов, создание и редактирование.

## Модели (backend)

| Модель | Описание |
|--------|----------|
| **Tag** | Тег курса: `name`, `slug` (уникальные). |
| **Course** | Курс: `title`, `slug`, `description`, `cover_image`, `author` (FK → User), `level` (beginner/intermediate/advanced), `language` (python/javascript/sql), `tags` (M2M → Tag), `is_published`, `created_at`, `updated_at`. |
| **CourseEnrollment** | Запись на курс: `user` (FK → User), `course` (FK → Course), `enrolled_at`, `completed_at` (nullable). Уникальная пара (user, course). |

## Права доступа

- **Чтение (GET list, GET detail):** все видят только **опубликованные** курсы (`is_published=True`). Админ при авторизации видит **все** курсы (включая неопубликованные).
- **Создание, изменение, удаление (POST/PUT/PATCH/DELETE):** только пользователь с `role="admin"`.
- **Подписка (POST enroll):** только авторизованный пользователь (любая роль).

## API endpoints

Базовый путь: `/api/courses/`. Идентификатор курса в URL — числовой `id`.

### GET /api/courses/

Каталог курсов с пагинацией и фильтрами.

**Доступ:** без токена — только опубликованные; с токеном админа — все курсы.

**Query-параметры:**

| Параметр | Тип | Описание |
|----------|-----|----------|
| level | string | `beginner`, `intermediate`, `advanced` |
| language | string | `python`, `javascript`, `sql` |
| is_published | boolean | Фильтр по статусу публикации |
| search | string | Поиск по полю `title` (icontains) |
| tags | string | Slug одного тега (точное совпадение по `tags__slug`) |
| page | int | Номер страницы (пагинация DRF, по умолчанию PAGE_SIZE=20) |

**Ответ (200):**
```json
{
    "count": 10,
    "next": "http://localhost:8000/api/courses/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "title": "Курс Python",
            "slug": "kurs-python",
            "level": "beginner",
            "language": "python",
            "cover_image": "/media/courses/covers/cover.jpg",
            "tags": [
                {"id": 1, "name": "Python", "slug": "python"}
            ],
            "created_at": "2026-02-13T12:00:00Z"
        }
    ]
}
```

---

### GET /api/courses/{id}/

Детальная информация о курсе.

**Доступ:** без токена — только опубликованный курс (иначе 404); с токеном админа — любой курс.

**Ответ (200):**
```json
{
    "id": 1,
    "title": "Курс Python",
    "slug": "kurs-python",
    "description": "Описание курса",
    "cover_image": "/media/courses/covers/cover.jpg",
    "author": {
        "id": 1,
        "username": "admin",
        "avatar": null
    },
    "level": "beginner",
    "language": "python",
    "tags": [
        {"id": 1, "name": "Python", "slug": "python"}
    ],
    "is_published": true,
    "lessons_count": 5,
    "created_at": "2026-02-13T12:00:00Z",
    "updated_at": "2026-02-13T14:00:00Z"
}
```

**Ошибки:** 404 — курс не найден или не опубликован (и запрос не от админа).

---

### POST /api/courses/ — только админ

Создание курса. Автор подставляется из `request.user`.

**Заголовок:** `Authorization: Bearer <access_token>` (пользователь с `role="admin"`).

**Запрос:**
```json
{
    "title": "Новый курс",
    "slug": "novyy-kurs",
    "description": "Описание",
    "level": "beginner",
    "language": "python",
    "tags": [1, 2],
    "is_published": false
}
```

| Поле | Обязательное | Описание |
|------|--------------|----------|
| title | Да | Минимум 3 символа |
| slug | Да | Уникальный в системе |
| description | Нет | Текст |
| cover_image | Нет | Файл/URL (ImageField) |
| level | Да | beginner / intermediate / advanced |
| language | Да | python / javascript / sql |
| tags | Нет | Список id тегов |
| is_published | Нет | По умолчанию false |

**Успешный ответ (201):** объект курса (поля как в CourseCreateUpdateSerializer, включая `id`).

**Ошибки:**
- 400 — валидация (например, короткий title, неуникальный slug).
- 401 — не авторизован.
- 403 — не админ.

---

### PUT /api/courses/{id}/ и PATCH /api/courses/{id}/ — только админ

Обновление курса. PUT — полная замена переданных полей, PATCH — частичное обновление.

**Заголовок:** `Authorization: Bearer <access_token>` (админ).

**Запрос (PATCH):**
```json
{
    "description": "Обновлённое описание",
    "is_published": true
}
```

Доступные для изменения поля: `title`, `slug`, `description`, `cover_image`, `level`, `language`, `tags`, `is_published`. Поля `id`, `author`, `created_at`, `updated_at`, `lessons_count` изменить нельзя.

**Ответ (200):** объект курса после обновления.

**Ошибки:** 400 (валидация), 401, 403, 404.

---

### DELETE /api/courses/{id}/ — только админ

Удаление курса.

**Заголовок:** `Authorization: Bearer <access_token>` (админ).

**Ответ:** 204 No Content.

**Ошибки:** 401, 403, 404.

---

### POST /api/courses/{id}/enroll/

Запись текущего пользователя на курс.

**Заголовок:** `Authorization: Bearer <access_token>`.

**Тело запроса:** пустое или `{}`.

**Успешный ответ (201):**
```json
{
    "detail": "Записаны."
}
```

**Повторная запись (409 Conflict):**
```json
{
    "detail": "Уже записаны."
}
```

**Ошибки:** 401 — не авторизован; 404 — курс не найден.

## Матрица доступа

| Endpoint | Гость | Студент | Админ |
|----------|-------|---------|-------|
| GET /api/courses/ | Только опубликованные | Только опубликованные | Все курсы |
| GET /api/courses/{id}/ | Только опубликованный | Только опубликованный | Любой курс |
| POST /api/courses/ | — | 403 | + |
| PUT/PATCH /api/courses/{id}/ | — | 403 | + |
| DELETE /api/courses/{id}/ | — | 403 | + |
| POST /api/courses/{id}/enroll/ | 401 | + | + |

## Структура файлов (backend)

```
backend/
├── apps/courses/
│   ├── models.py           # Tag, Course, CourseEnrollment; CourseManager.published()
│   ├── serializers.py      # TagShort, CourseList, CourseDetail, CourseCreateUpdate
│   ├── filters.py          # CourseFilter (level, language, is_published, search, tags)
│   ├── permissions.py      # IsAdminOrReadOnly
│   ├── views.py            # CourseViewSet (CRUD + action enroll)
│   └── urls.py             # Router: courses/
└── tests/courses/
    ├── __init__.py
    └── test_views.py       # TestCourseViewSet — 24 теста
```

## Фронтенд

### Страницы и маршруты

| Маршрут | Описание |
|---------|----------|
| `/courses` | Каталог курсов: список карточек, фильтры (поиск, уровень, язык), пагинация. |
| `/courses/[id]` | Детальная страница курса: описание, автор, теги, уроки; кнопка «Записаться на курс» (для авторизованных). При повторной записи отображается «Вы уже записаны». |
| `/admin` | Дашборд админ-панели, ссылка на управление курсами. |
| `/admin/courses` | Список всех курсов (для админа): таблица, ссылки «Редактировать» и «Открыть». |
| `/admin/courses/new` | Форма создания курса (title, slug, description, level, language, is_published). |
| `/admin/courses/[id]/edit` | Форма редактирования курса, предзаполненная данными с API. |

### Компоненты и API

- **Типы:** `frontend/src/types/course.ts` — Course, CourseList, Tag, CourseCreateUpdate, PaginatedResponse, константы LEVEL_CHOICES, LANGUAGE_CHOICES.
- **API-клиент:** `frontend/src/lib/api.ts` — getCourses(params?, authenticated?), getCourse(id, authenticated?), createCourse(data), updateCourse(id, data), deleteCourse(id), enrollCourse(id), getMediaUrl(path).
- **Авторизация:** `frontend/src/lib/auth.ts` — getAccessToken(), setAccessToken(), clearAccessToken() (localStorage). Для вызовов create/update/delete/enroll передаётся токен через заголовок.
- **Компонент:** `frontend/src/components/CourseCard.tsx` — карточка курса (обложка, название, уровень, язык, теги), ссылка на `/courses/[id]`.

Каталог и детальная страница запрашивают курсы без токена (или с токеном админа для полного списка). Подписка и админские операции выполняются с токеном (админ — для создания/редактирования/удаления).

## Тесты

24 теста в `tests.courses.test_views.TestCourseViewSet` покрывают:

- list: успех, пагинация, фильтры (level, language, search), админ видит все курсы.
- retrieve: успех, 404, неопубликованный для анонима (404) и для админа (200).
- create: успех админа (201, автор в БД), 403 студента и гостя, 400 при отсутствии/коротком title.
- update/partial_update: успех админа, 403 студента.
- delete: успех админа (204, запись удалена), 403 студента.
- enroll: 201 при первой записи, 409 при повторной, 401 без токена.

Запуск:

```bash
python manage.py test tests.courses -v2
# или все тесты
python manage.py test tests -v2
```

Автор: claude
