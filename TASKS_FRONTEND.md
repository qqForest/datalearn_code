# DataLearn — Frontend задачи

> При реализации задачи — добавить дату завершения: `[x]` → `[x] (YYYY-MM-DD)`
> Незавершённые задачи: `[ ]`
> Этапы выполняются последовательно: 1 → 2 → 3 → (4, 5, 6, 7 параллельно)

---

## Этап 1 — Конфигурация и типы (Фундамент)

- [x] (2026-04-15) `package.json` — зависимости (Next.js 14, React, TypeScript, Tailwind, Shadcn UI, Monaco Editor)
- [x] (2026-04-15) `next.config.js` — конфигурация Next.js (proxy на API, переменные окружения)
- [x] (2026-04-15) `tailwind.config.ts` — конфигурация Tailwind CSS
- [x] (2026-04-15) `tsconfig.json` — конфигурация TypeScript
- [x] (2026-04-15) `postcss.config.js` — PostCSS для Tailwind
- [x] (2026-04-15) `src/types/user.ts` — типы `User`, `Role`, `UserShort`
- [x] (2026-04-15) `src/types/course.ts` — типы `Course`, `CourseShort`, `Lesson`, `LessonShort`, `CodeTask`, `Tag`, `Hint`, `CourseEnrollment`
- [x] (2026-04-15) `src/types/progress.ts` — типы `UserProgress`, `Achievement`, `ProgressStatus`
- [x] (2026-04-15) `src/lib/utils.ts` — утилиты: `cn()`, `formatDate()`, `truncate()`

---

## Этап 2 — Слой API и аутентификации

- [x] (2026-04-15) `src/lib/auth.ts`
  - [x] (2026-04-15) Хранение access/refresh токенов в localStorage
  - [x] (2026-04-15) `getAccessToken()`, `getRefreshToken()`, `setTokens()`, `clearTokens()`
  - [x] (2026-04-15) `isAuthenticated()` — проверка наличия токена
  - [x] (2026-04-15) `decodeToken()` — извлечение role и user_id из JWT payload
- [x] (2026-04-15) `src/lib/api.ts`
  - [x] (2026-04-15) Базовый fetch-клиент с заголовком `Authorization: Bearer`
  - [x] (2026-04-15) Авто-рефреш токена при 401 (повтор запроса с новым access)
  - [x] (2026-04-15) Обёртки для всех endpoints:
    - [x] (2026-04-15) `authApi` — register, login, refresh, logout
    - [x] (2026-04-15) `usersApi` — me, updateMe, list, getById, update, delete
    - [x] (2026-04-15) `coursesApi` — list (с фильтрами), getBySlug, create, update, delete, enroll
    - [x] (2026-04-15) `lessonsApi` — list, getById, submit
    - [x] (2026-04-15) `codeRunnerApi` — runCode
    - [x] (2026-04-15) `progressApi` — getProgress, getAchievements
    - [x] (2026-04-15) `uploadsApi` — uploadFile
- [x] (2026-04-15) `src/contexts/AuthContext.tsx`
  - [x] (2026-04-15) Хранение текущего пользователя (`User | null`)
  - [x] (2026-04-15) `login()`, `logout()`, `register()` — методы контекста
  - [x] (2026-04-15) Авто-загрузка профиля при наличии токена (на старте)
  - [x] (2026-04-15) `isAdmin` — вычисляемое свойство из role
- [x] (2026-04-15) `src/contexts/ThemeContext.tsx`
  - [x] (2026-04-15) `theme: 'light' | 'dark'`
  - [x] (2026-04-15) `toggleTheme()` — с сохранением в localStorage
  - [x] (2026-04-15) Применение класса `dark` на `<html>`
- [x] (2026-04-15) `src/hooks/useAuth.ts`
  - [x] (2026-04-15) Доступ к `AuthContext`
  - [x] (2026-04-15) `useRequireAuth()` — редирект на `/auth/login` если не авторизован
  - [x] (2026-04-15) `useRequireAdmin()` — редирект если не admin
- [x] (2026-04-15) `src/hooks/useToast.ts`
  - [x] (2026-04-15) `toast(message, type)` — success / error / info
  - [x] (2026-04-15) Хранение очереди toast-уведомлений

---

## Этап 3 — Layout и базовые компоненты

- [x] (2026-04-15) Shadcn UI — компоненты созданы вручную (npx недоступен без Node.js)
  - [x] (2026-04-15) Компоненты: Button, Card, Input, Badge, Dialog, Toaster, Select, Skeleton, Separator, Avatar
- [x] (2026-04-15) `src/app/globals.css` — Tailwind directives + Shadcn CSS-переменные light/dark
- [x] (2026-04-15) `src/app/layout.tsx`
  - [x] (2026-04-15) Подключение провайдеров: `AuthContext`, `ThemeContext`
  - [x] (2026-04-15) Подключение `Navigation`
  - [x] (2026-04-15) Toast-контейнер
  - [x] (2026-04-15) Базовые мета-теги
- [x] (2026-04-15) `src/components/Navigation.tsx`
  - [x] (2026-04-15) Логотип + ссылки (Курсы)
  - [x] (2026-04-15) Кнопки Войти / Зарегистрироваться для гостей
  - [x] (2026-04-15) Аватар + меню для авторизованных (Профиль, Выйти)
  - [x] (2026-04-15) Ссылка Admin для роли admin
  - [x] (2026-04-15) Адаптивное мобильное меню (бургер)
- [x] (2026-04-15) `src/components/ThemeToggle.tsx` — кнопка переключения light/dark
- [x] (2026-04-15) `src/components/ProgressBar.tsx` — прогресс-бар с процентом
- [x] (2026-04-15) `src/components/CourseCard.tsx`
  - [x] (2026-04-15) Обложка, заголовок, уровень, язык, автор
  - [x] (2026-04-15) Badge с level (beginner / intermediate / advanced)
  - [x] (2026-04-15) Ссылка на страницу курса
- [x] (2026-04-15) `src/components/MarkdownRenderer.tsx`
  - [x] (2026-04-15) Рендер `content_markdown` через `react-markdown`
  - [x] (2026-04-15) Подсветка синтаксиса в блоках кода (rehype-highlight)

---

## Этап 4 — Auth-страницы

- [x] (2026-04-15) `src/app/auth/login/page.tsx`
  - [x] (2026-04-15) Форма: username, password
  - [x] (2026-04-15) Вызов `authApi.login()` → сохранение токенов
  - [x] (2026-04-15) Редирект на `/courses` после успеха
  - [x] (2026-04-15) Вывод ошибок (неверный логин/пароль)
  - [x] (2026-04-15) Ссылка на регистрацию
- [x] (2026-04-15) `src/app/auth/register/page.tsx`
  - [x] (2026-04-15) Форма: username, email, password, password2
  - [x] (2026-04-15) Вызов `authApi.register()` → авто-логин после регистрации
  - [x] (2026-04-15) Вывод ошибок валидации с бэка (по полям)
  - [x] (2026-04-15) Ссылка на вход

---

## Этап 5 — Публичные страницы (курсы)

- [x] (2026-04-18) `src/hooks/useCourses.ts`
  - [x] (2026-04-18) `fetchCourses(filters)` — загрузка списка с фильтрами
  - [x] (2026-04-18) `fetchCourse(slug)` — загрузка одного курса
  - [x] (2026-04-18) Состояния: loading, error, data
- [x] (2026-04-18) `src/app/page.tsx` — главная страница
  - [x] (2026-04-18) Hero-секция (заголовок, описание, CTA-кнопка)
  - [x] (2026-04-18) Сетка из последних/популярных курсов (через `CourseCard`)
- [x] (2026-04-18) `src/app/courses/page.tsx` — каталог курсов
  - [x] (2026-04-18) Фильтры: level (Select), language (Select), поиск (Input)
  - [x] (2026-04-18) Сетка карточек курсов с пагинацией
  - [x] (2026-04-18) Skeleton-загрузка пока данные fetching
  - [x] (2026-04-18) Состояние "курсов нет" (empty state)
- [x] (2026-04-18) `src/app/courses/[id]/page.tsx` — страница курса
  - [x] (2026-04-18) Обложка, заголовок, описание, автор, теги
  - [x] (2026-04-18) Список уроков (только для записанных)
  - [x] (2026-04-18) Кнопка "Записаться" (для не записанных)
  - [x] (2026-04-18) Кнопка "Продолжить" (для записанных — переход к первому незавершённому уроку)
  - [x] (2026-04-18) Прогресс-бар по курсу (для записанных)
- [x] (2026-04-18) `src/app/profile/page.tsx` — профиль пользователя
  - [x] (2026-04-18) Аватар, имя, email, bio
  - [x] (2026-04-18) Форма редактирования профиля (PATCH /api/users/me/)
  - [x] (2026-04-18) Список курсов в прогрессе
  - [x] (2026-04-18) Список заработанных достижений (Achievement badges)

---

## Этап 6 — Страница урока (ключевая фича)

- [x] (2026-04-18) `src/components/CodeEditor.tsx`
  - [x] (2026-04-18) Monaco Editor с поддержкой Python и JavaScript
  - [x] (2026-04-18) Настройка темы (light/dark синхронно с ThemeContext)
  - [x] (2026-04-18) Стартовый код из `CodeTask.starter_code`
  - [x] (2026-04-18) Полноэкранный режим
- [x] (2026-04-18) `src/components/LessonSidebar.tsx`
  - [x] (2026-04-18) Список уроков курса с порядковыми номерами
  - [x] (2026-04-18) Статус урока (не начат / в процессе / завершён) через иконки
  - [x] (2026-04-18) Ссылка на текущий урок (активный пункт выделен)
  - [x] (2026-04-18) Коллапс/раскрытие на мобиле
- [x] (2026-04-18) `src/app/lesson/[id]/page.tsx`
  - [x] (2026-04-18) Левая колонка: `LessonSidebar`
  - [x] (2026-04-18) Центр: `MarkdownRenderer` с контентом урока
  - [x] (2026-04-18) Правая колонка (или нижняя): `CodeEditor` + панель вывода
  - [x] (2026-04-18) Кнопка **Run** — POST `/api/run-code/` → вывод stdout/stderr
  - [x] (2026-04-18) Кнопка **Submit** — POST `/api/lessons/:id/submit/` → проверка решения
  - [x] (2026-04-18) Отображение результата: ✓ Пройдено / ✗ Ошибка + вывод
  - [x] (2026-04-18) Подсказки (Hint) — раскрываются по кнопке по одной
  - [x] (2026-04-18) Переход к следующему уроку после успешного submit

---

## Этап 7 — Admin-панель

- [x] (2026-04-18) `src/app/admin/page.tsx` — дашборд
  - [x] (2026-04-18) Карточки статистики: кол-во курсов, юзеров, студентов (через существующие API)
  - [x] (2026-04-18) Guard: редирект если не admin
- [x] (2026-04-18) `src/app/admin/courses/page.tsx` — управление курсами
  - [x] (2026-04-18) Таблица курсов: title, level (Badge), language, author, actions
  - [x] (2026-04-18) Кнопки: Создать, Редактировать, Удалить (с Dialog подтверждением)
  - [x] (2026-04-18) Переключатель is_published перенесён на страницу редактирования (CourseListSerializer не возвращает is_published)
- [x] (2026-04-18) `src/app/admin/courses/new/page.tsx` — создание курса
  - [x] (2026-04-18) Форма: title, description, level, language, cover_image (upload)
  - [x] (2026-04-18) POST `/api/courses/` при submit
  - [x] (2026-04-18) Редирект на список после успеха
- [x] (2026-04-18) `src/app/admin/courses/[id]/edit/page.tsx` — редактирование курса
  - [x] (2026-04-18) Предзаполненная форма (GET `/api/courses/:slug/`)
  - [x] (2026-04-18) PUT/PATCH при submit
  - [x] (2026-04-18) Управление уроками курса (список + ссылки)
- [x] (2026-04-18) `src/app/admin/students/page.tsx` — список студентов
  - [x] (2026-04-18) Таблица: username, email, is_active (Badge), date_joined
  - [x] (2026-04-18) Фильтр по поиску (GET `/api/users/?role=student&search=...`)
  - [x] (2026-04-18) Просмотр профиля студента (courses_count отсутствует в API — поле исключено)

---

## Зависимости между этапами

```
Этап 1 (типы и конфиг)
    └── Этап 2 (api + auth)
            └── Этап 3 (layout + компоненты)
                    ├── Этап 4 (auth-страницы)
                    ├── Этап 5 (курсы)
                    ├── Этап 6 (урок + редактор)  ← сложнейший
                    └── Этап 7 (admin)
```

Этапы 4–7 независимы друг от друга и могут выполняться в любом порядке после завершения Этапов 1–3.
