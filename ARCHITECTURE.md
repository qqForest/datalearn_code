# DataLearn на Django — Архитектура с нуля

## Стек технологий

**Backend:** Django 5 + Django REST Framework
**Frontend:** Next.js 14 (React, TypeScript)
**БД:** PostgreSQL
**Кэш / очереди:** Redis + Celery (для выполнения кода)
**Песочница кода:** Docker-контейнеры
**Аутентификация:** JWT (djangorestframework-simplejwt)
**Хранение файлов:** S3 / MinIO (видео, аватарки)

---

## Деление фронт / бэк

```
codelume/
├── backend/          # Django — REST API, бизнес-логика, БД
└── frontend/         # Next.js — интерфейс, SSR, роутинг
```

Фронт и бэк — два отдельных приложения. Фронт обращается к бэку через REST API. В проде — nginx раздаёт фронт и проксирует `/api/` на Django.

---

## Структура backend/

```
backend/
├── manage.py
├── requirements.txt
├── Dockerfile
├── config/                     # Настройки проекта
│   ├── settings/
│   │   ├── base.py             # Общие настройки
│   │   ├── dev.py              # Локальная разработка
│   │   └── prod.py             # Продакшен
│   ├── urls.py                 # Корневой роутер
│   ├── celery.py               # Конфигурация Celery
│   └── wsgi.py
│
├── apps/
│   ├── users/                  # Пользователи и роли
│   │   ├── models.py           # User (AbstractUser), роли: student / admin
│   │   ├── serializers.py      # Сериализация User
│   │   ├── views.py            # Регистрация, профиль, список юзеров
│   │   ├── urls.py
│   │   ├── permissions.py      # IsAdmin, IsStudent
│   │   ├── admin.py
│   │   └── tests.py
│   │
│   ├── auth/                   # Аутентификация
│   │   ├── views.py            # Login (JWT), Register, Refresh, Logout
│   │   ├── serializers.py
│   │   └── urls.py
│   │
│   ├── courses/                # Курсы
│   │   ├── models.py           # Course, CourseEnrollment
│   │   ├── serializers.py
│   │   ├── views.py            # CRUD курсов, подписка, каталог
│   │   ├── urls.py
│   │   ├── filters.py          # Фильтрация по уровню, языку, тегам
│   │   ├── permissions.py      # Только админ создаёт/редактирует
│   │   └── tests.py
│   │
│   ├── lessons/                # Уроки
│   │   ├── models.py           # Lesson, LessonStep, Hint, CodeTask
│   │   ├── serializers.py
│   │   ├── views.py            # Получение урока, отправка решения
│   │   ├── urls.py
│   │   └── tests.py
│   │
│   ├── progress/               # Прогресс и достижения
│   │   ├── models.py           # UserProgress, Achievement, UserAchievement
│   │   ├── serializers.py
│   │   ├── views.py            # Прогресс по курсу, список достижений
│   │   ├── signals.py          # Автоначисление ачивок по событиям
│   │   ├── urls.py
│   │   └── tests.py
│   │
│   ├── code_runner/            # Выполнение кода
│   │   ├── tasks.py            # Celery-таска: запуск кода в Docker
│   │   ├── views.py            # POST /api/run-code/
│   │   ├── docker_sandbox.py   # Логика запуска контейнера
│   │   ├── urls.py
│   │   └── tests.py
│   │
│   └── uploads/                # Загрузка файлов
│       ├── models.py           # UploadedFile
│       ├── views.py            # Загрузка видео, изображений
│       ├── urls.py
│       └── storage.py          # S3-бэкенд
```

---

## Структура frontend/

```
frontend/
├── package.json
├── next.config.js
├── Dockerfile
├── public/
│   └── images/
├── src/
│   ├── app/                        # App Router (страницы)
│   │   ├── layout.tsx              # Корневой layout
│   │   ├── page.tsx                # Главная
│   │   ├── auth/
│   │   │   ├── login/page.tsx
│   │   │   └── register/page.tsx
│   │   ├── courses/
│   │   │   ├── page.tsx            # Каталог
│   │   │   └── [id]/page.tsx       # Страница курса
│   │   ├── lesson/
│   │   │   └── [id]/page.tsx       # Прохождение урока
│   │   ├── profile/
│   │   │   └── page.tsx
│   │   └── admin/
│   │       ├── page.tsx            # Дашборд
│   │       ├── courses/
│   │       │   ├── page.tsx        # Список курсов
│   │       │   ├── new/page.tsx    # Создание
│   │       │   └── [id]/edit/page.tsx
│   │       └── students/page.tsx
│   │
│   ├── components/
│   │   ├── ui/                     # Shadcn UI (button, card, input...)
│   │   ├── CodeEditor.tsx          # Monaco Editor
│   │   ├── MarkdownRenderer.tsx
│   │   ├── Navigation.tsx
│   │   ├── CourseCard.tsx
│   │   ├── LessonSidebar.tsx
│   │   ├── ProgressBar.tsx
│   │   └── ThemeToggle.tsx
│   │
│   ├── lib/
│   │   ├── api.ts                  # fetch-обёртки к Django API
│   │   ├── auth.ts                 # Хранение JWT, refresh-логика
│   │   └── utils.ts
│   │
│   ├── hooks/
│   │   ├── useAuth.ts
│   │   ├── useCourses.ts
│   │   └── useToast.ts
│   │
│   ├── contexts/
│   │   ├── AuthContext.tsx
│   │   └── ThemeContext.tsx
│   │
│   └── types/
│       ├── course.ts               # Course, Lesson, CodeTask
│       ├── user.ts                 # User, Role
│       └── progress.ts             # Progress, Achievement
```

---

## Схема БД (основные модели)

```
User
├── id, email, username, password_hash
├── role: student | admin
├── avatar, bio
└── created_at

Course
├── id, title, description, cover_image
├── author → User (admin)
├── level: beginner | intermediate | advanced
├── language: python | javascript | ...
├── is_published, created_at
└── tags (ManyToMany → Tag)

CourseEnrollment
├── user → User
├── course → Course
├── enrolled_at
└── completed_at (nullable)

Lesson
├── id, course → Course
├── title, order
├── content_markdown
└── is_published

CodeTask
├── id, lesson → Lesson
├── description
├── starter_code
├── expected_output
├── test_code
└── language

Hint
├── id, lesson → Lesson
├── order, text

UserProgress
├── user → User
├── lesson → Lesson
├── status: not_started | in_progress | completed
├── submitted_code
└── completed_at

Achievement
├── id, title, description, icon
└── condition (JSON)

UserAchievement
├── user → User
├── achievement → Achievement
└── earned_at

UploadedFile
├── id, file_url, file_type
├── uploaded_by → User
└── created_at
```

---

## API endpoints (Django REST)

```
# Аутентификация
POST   /api/auth/register/
POST   /api/auth/login/            → JWT access + refresh
POST   /api/auth/refresh/
POST   /api/auth/logout/

# Пользователи
GET    /api/users/me/              → текущий профиль
PUT    /api/users/me/              → обновление профиля
GET    /api/users/                 → список (только админ), фильтры: role, search
GET    /api/users/:id/             → профиль юзера (админ)
PUT    /api/users/:id/             → обновление пользователя (админ или владелец)
PATCH  /api/users/:id/             → частичное обновление (админ или владелец)
DELETE /api/users/:id/             → удаление/деактивация (админ или владелец)

# Курсы
GET    /api/courses/               → каталог (фильтры, пагинация)
GET    /api/courses/:id/           → детали курса
POST   /api/courses/               → создание (админ)
PUT    /api/courses/:id/           → редактирование (админ)
DELETE /api/courses/:id/           → удаление (админ)
POST   /api/courses/:id/enroll/    → подписка на курс

# Уроки
GET    /api/lessons/:id/           → содержимое урока
POST   /api/lessons/:id/submit/    → отправка решения

# Выполнение кода
POST   /api/run-code/              → запуск кода в песочнице

# Прогресс
GET    /api/progress/              → прогресс текущего юзера
GET    /api/achievements/          → список достижений

# Загрузки
POST   /api/upload/                → загрузка файла

# Админ-статистика
GET    /api/admin/stats/           → дашборд (кол-во юзеров, курсов...)
```

---

## Docker Compose (деплой)

```
services:
  db:          PostgreSQL
  redis:       Redis
  backend:     Django (gunicorn)
  celery:      Celery worker (выполнение кода)
  frontend:    Next.js (node)
  nginx:       Проксирование, раздача статики
  sandbox:     Docker-in-Docker для безопасного запуска кода
```

---

## Порядок реализации

1. **backend/config** — настройки, подключение PostgreSQL, JWT
2. **apps/users + apps/auth** — модель юзера, регистрация, логин
3. **apps/courses** — CRUD курсов, каталог, фильтры
4. **apps/lessons** — модели уроков, задач, подсказок
5. **apps/code_runner** — Celery + Docker-песочница
6. **apps/progress** — прогресс, достижения, сигналы
7. **apps/uploads** — загрузка файлов
8. **frontend** — страницы, компоненты, интеграция с API
9. **Docker Compose** — сборка всего в контейнеры
10. **Тесты** — юнит + интеграционные по каждому app
