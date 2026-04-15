# DataLearn — Задачи проекта

> При реализации задачи — добавить дату завершения: `[x]` → `[x] (2026-02-15)`
> Незавершённые задачи: `[ ]`

---

## P0 — Критичное (без этого проект не работает)

### 1. Инфраструктура и конфигурация
- [x] (2026-02-13) Инициализация Django-проекта (settings, manage.py, wsgi)
- [x] (2026-02-13) Docker Compose (PostgreSQL, Redis, Django, Celery, Nginx)
- [x] (2026-02-13) Структура приложений backend/apps/
- [x] (2026-04-07) Настройка CI/CD (линтер, тесты при пуше)

### 2. Аутентификация (backend)
- [x] (2026-02-13) Регистрация пользователя (POST /api/auth/register/)
  - [x] (2026-02-13) Сериализатор с валидацией (email, username, password)
  - [x] (2026-02-13) View (RegisterView)
  - [x] (2026-02-13) Тесты
- [x] (2026-02-13) Вход по JWT (POST /api/auth/login/)
  - [x] (2026-04-07) Кастомизация токена (добавить role в payload)
  - [x] (2026-02-13) Тесты
- [x] (2026-02-13) Обновление токена (POST /api/auth/refresh/)
- [x] (2026-02-13) Выход (POST /api/auth/logout/) — blacklist refresh-токена
  - [x] (2026-02-13) Тесты

### 3. Пользователи (backend)
- [x] (2026-02-13) Модель User (AbstractUser, role, avatar, bio)
- [x] (2026-02-13) API управления пользователями
  - [x] (2026-02-13) GET /api/users/me/ — текущий профиль
  - [x] (2026-02-13) PATCH /api/users/me/ — обновление профиля
  - [x] (2026-02-13) GET /api/users/ — список (только админ)
  - [x] (2026-02-13) GET /api/users/:id/ — детали (админ)
  - [x] (2026-02-13) Сериализаторы (UserListSerializer, UserDetailSerializer)
  - [x] (2026-02-13) Permissions (IsAdmin, IsOwnerOrAdmin)
  - [x] (2026-02-13) Тесты

### 4. Курсы (backend)
- [x] (2026-02-13) Модели (Course, Tag, CourseEnrollment)
- [x] (2026-02-15) CRUD API курсов
  - [x] (2026-02-15) CourseViewSet (list, retrieve, create, update, delete)
  - [x] (2026-02-15) Сериализаторы (CourseListSerializer, CourseDetailSerializer)
  - [x] (2026-02-15) Фильтрация (уровень, язык, теги, поиск)
  - [x] (2026-02-15) Permissions (IsAdminOrReadOnly)
  - [x] (2026-02-15) Тесты
- [x] (2026-02-15) Подписка на курс (POST /api/courses/:id/enroll/)
  - [x] (2026-02-15) Тесты

### 5. Уроки (backend)
- [x] (2026-02-13) Модели (Lesson, CodeTask, Hint)
- [x] (2026-02-15) API уроков
  - [x] (2026-02-15) LessonViewSet (list, retrieve — в контексте курса)
  - [x] (2026-02-15) Сериализаторы (LessonListSerializer, LessonDetailSerializer)
  - [x] (2026-02-15) Вложенные CodeTask и Hint в детальном сериализаторе
  - [x] (2026-02-15) Permissions (доступ только подписанным на курс)
  - [x] (2026-02-15) Тесты

---

## P1 — Важное (основной пользовательский опыт)

### 6. Выполнение кода (backend)
- [x] (2026-02-15) POST /api/run-code/ — приём кода от пользователя
  - [x] (2026-02-15) Celery-задача run_user_code
  - [x] (2026-02-15) Docker-песочница (изолированный запуск)
  - [x] (2026-02-15) Лимиты: время (10 сек), память (128 МБ)
  - [x] (2026-02-15) Возврат stdout/stderr и статуса
  - [x] (2026-02-15) Тесты

### 7. Прогресс и достижения (backend)
- [x] (2026-02-13) Модели (UserProgress, Achievement, UserAchievement)
- [x] (2026-02-15) API прогресса
  - [x] (2026-02-15) POST /api/lessons/:id/submit/ — отправка решения
  - [x] (2026-02-15) GET /api/progress/ — прогресс текущего юзера
  - [x] (2026-02-15) Автоматическая проверка решения (сравнение вывода)
  - [x] (2026-02-15) Тесты
- [x] (2026-02-15) Достижения
  - [x] (2026-02-15) GET /api/achievements/ — список достижений
  - [x] (2026-02-15) Сигналы для автоначисления (первый урок, первый курс и т.д.)
  - [x] (2026-02-15) Тесты

---

## P2 — Фронтенд (Next.js 14)

> Подробный план с подзадачами: [TASKS_FRONTEND.md](TASKS_FRONTEND.md)

### 8. Этап 1 — Конфигурация и типы
- [x] (2026-04-15) package.json, next.config.js, tailwind.config.ts, tsconfig.json, postcss.config.js
- [x] (2026-04-15) src/types/ — User, Course, Lesson, CodeTask, Tag, Progress, Achievement
- [x] (2026-04-15) src/lib/utils.ts — утилиты cn(), formatDate()

### 9. Этап 2 — Слой API и аутентификации
- [x] (2026-04-15) src/lib/auth.ts — JWT storage, decode, refresh
- [x] (2026-04-15) src/lib/api.ts — fetch-клиент с авто-рефрешем, обёртки всех endpoints
- [x] (2026-04-15) src/contexts/AuthContext.tsx — текущий пользователь, login/logout
- [x] (2026-04-15) src/contexts/ThemeContext.tsx — light/dark mode
- [x] (2026-04-15) src/hooks/useAuth.ts, useToast.ts

### 10. Этап 3 — Layout и базовые компоненты
- [x] (2026-04-15) Shadcn UI компоненты вручную (Button, Card, Input, Badge, Dialog, Select, Skeleton, Separator, Avatar, Toaster)
- [x] (2026-04-15) src/app/globals.css, src/app/layout.tsx — корневой layout с провайдерами
- [x] (2026-04-15) Navigation, ThemeToggle, ProgressBar, CourseCard, MarkdownRenderer

### 11. Этап 4 — Auth-страницы
- [ ] auth/login/page.tsx — форма входа + JWT
- [ ] auth/register/page.tsx — форма регистрации

### 12. Этап 5 — Публичные страницы (курсы)
- [ ] app/page.tsx — главная (hero + курсы)
- [ ] courses/page.tsx — каталог с фильтрами и пагинацией
- [ ] courses/[id]/page.tsx — страница курса, Enroll, прогресс
- [ ] profile/page.tsx — профиль, достижения

### 13. Этап 6 — Страница урока (ключевая фича)
- [ ] CodeEditor.tsx — Monaco Editor (Python/JS, dark/light)
- [ ] LessonSidebar.tsx — список уроков со статусами
- [ ] lesson/[id]/page.tsx — markdown + редактор + Run + Submit + Hints

### 14. Этап 7 — Admin-панель
- [ ] admin/page.tsx — дашборд со статистикой
- [ ] admin/courses/ — CRUD курсов
- [ ] admin/students/page.tsx — список студентов


