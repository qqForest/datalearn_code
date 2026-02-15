# DataLearn — Правила для Claude Code

## Проект

Образовательная платформа для изучения программирования. Django 5 + DRF (бэкенд), Next.js 14 (фронтенд), PostgreSQL, Redis, Celery.

## Документация

- [ARCHITECTURE.md](ARCHITECTURE.md) — архитектура, стек, структура файлов, схема БД, API endpoints
- [TASKS.md](TASKS.md) — задачи проекта с приоритетами и статусами
- [docs/docker.md](docs/docker.md) — Docker-команды, запуск, разработка

## Язык общения

Всегда отвечай на русском. Технические термины и идентификаторы кода оставляй как есть.

## Структура проекта

- `backend/` — Django REST API, бизнес-логика
- `frontend/` — Next.js, React-компоненты, UI
- `docs/` — документация (backend/, frontend/)
- `docker-compose.yml` — оркестрация всех сервисов

## Правила разработки

### Бэкенд (Django) — строгие паттерны

#### Структура приложений
- Каждая сущность — отдельное приложение в `backend/apps/`
- Тесты лежат в `backend/tests/`, зеркально повторяя структуру apps
- Миграции коммитить всегда

#### Модели (`models.py`)

```python
from django.db import models


class Course(models.Model):
    """Только docstring если модель неочевидна."""

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["slug"]),
        ]

    def __str__(self):
        return self.title
```

Правила:
- Каждая модель имеет `created_at` и `updated_at`
- Всегда указывай `class Meta` с `ordering`
- Добавляй `indexes` для полей, по которым будет фильтрация/поиск
- `__str__` — обязательно
- `max_length` — всегда явно
- Связи: `related_name` — всегда явно, формат `related_name="courses"` (множественное число)
- `on_delete` — осознанный выбор: `CASCADE` для дочерних, `PROTECT` для справочников, `SET_NULL` для опциональных
- Бизнес-логику модели выносить в методы модели, а не во views
- Тяжёлые выборки — в кастомный Manager

```python
class CourseManager(models.Manager):
    def published(self):
        return self.filter(is_published=True)

class Course(models.Model):
    objects = CourseManager()
```

#### Сериализаторы (`serializers.py`)

```python
from rest_framework import serializers
from apps.courses.models import Course


class CourseListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id", "title", "slug", "level", "cover_image", "created_at"]
        read_only_fields = ["id", "created_at"]


class CourseDetailSerializer(serializers.ModelSerializer):
    lessons_count = serializers.IntegerField(source="lessons.count", read_only=True)
    author = UserShortSerializer(read_only=True)

    class Meta:
        model = Course
        fields = "__all__"
        read_only_fields = ["id", "author", "created_at", "updated_at"]
```

Правила:
- Два сериализатора на сущность: `*ListSerializer` (для списка, минимум полей) и `*DetailSerializer` (для детали)
- `fields` — явный список для List, допустимо `"__all__"` для Detail
- `read_only_fields` — всегда указывать
- Валидация — через `validate_<field>()` или `validate()` в сериализаторе
- Вложенные объекты — отдельный `*ShortSerializer` (id + 1-2 поля), не вкладывать полные сериализаторы

```python
def validate_title(self, value):
    if len(value) < 3:
        raise serializers.ValidationError("Минимум 3 символа.")
    return value
```

#### Views (`views.py`)

```python
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.courses.models import Course
from apps.courses.serializers import CourseListSerializer, CourseDetailSerializer
from apps.courses.permissions import IsAdminOrReadOnly
from apps.courses.filters import CourseFilter


class CourseViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminOrReadOnly]
    filterset_class = CourseFilter
    lookup_field = "slug"

    def get_queryset(self):
        return (
            Course.objects
            .published()
            .select_related("author")
            .prefetch_related("tags")
        )

    def get_serializer_class(self):
        if self.action == "list":
            return CourseListSerializer
        return CourseDetailSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def enroll(self, request, slug=None):
        course = self.get_object()
        enrollment, created = CourseEnrollment.objects.get_or_create(
            user=request.user, course=course
        )
        if not created:
            return Response(
                {"detail": "Уже записаны."}, status=status.HTTP_409_CONFLICT
            )
        return Response({"detail": "Записаны."}, status=status.HTTP_201_CREATED)
```

Правила:
- `ModelViewSet` — основной класс для CRUD
- `select_related` / `prefetch_related` — ВСЕГДА для связанных объектов, без исключений
- `get_serializer_class()` — разные сериализаторы для list / detail
- `perform_create()` — для привязки автора из request.user
- Дополнительные действия — через `@action`, не через отдельные APIView
- Не писать логику в views — вызывать методы модели или сервисный слой
- Ответы: стандартные HTTP-коды, `{"detail": "..."}` для сообщений

#### Permissions (`permissions.py`)

```python
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.role == "admin"
```

Правила:
- Один файл `permissions.py` на приложение
- Наследоваться от `BasePermission`
- Имена: `Is*` (IsAdmin, IsOwner, IsAdminOrReadOnly)

#### URLs (`urls.py`)

```python
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.courses.views import CourseViewSet

router = DefaultRouter()
router.register("courses", CourseViewSet, basename="course")

urlpatterns = [
    path("", include(router.urls)),
]
```

Правила:
- ViewSet → Router, всегда
- `basename` — всегда явно
- Не использовать `path()` для CRUD — только Router
- `@action` маршруты — через ViewSet, не через отдельные path

#### Фильтрация (`filters.py`)

```python
import django_filters
from apps.courses.models import Course


class CourseFilter(django_filters.FilterSet):
    level = django_filters.ChoiceFilter(choices=Course.LEVEL_CHOICES)
    search = django_filters.CharFilter(field_name="title", lookup_expr="icontains")

    class Meta:
        model = Course
        fields = ["level", "language", "is_published"]
```

Правила:
- Использовать `django-filter`, не писать фильтрацию руками
- Поиск — через `icontains`, не `exact`

#### Celery-задачи (`tasks.py`)

```python
from celery import shared_task


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def run_user_code(self, submission_id):
    ...
```

Правила:
- `@shared_task` — всегда
- `bind=True` + `max_retries` для задач с внешними зависимостями
- Задача принимает только примитивы (id, строки), не ORM-объекты

#### Миграции

Автоматические миграции генерируются через `makemigrations`. Ручные миграции — только для данных или сложных операций.

##### Именование файлов миграций

Автогенерированные имена (`0002_auto_...`) — переименовывать в осмысленные:

```bash
# Генерация
python manage.py makemigrations courses

# Переименовать файл
mv 0002_auto_20260213_1200.py 0002_add_course_language_field.py
```

Формат имени: `NNNN_<действие>_<что>.py`

| Действие         | Пример                                  |
|------------------|-----------------------------------------|
| Создание модели  | `0001_initial.py`                       |
| Добавление поля  | `0002_add_course_language_field.py`      |
| Удаление поля    | `0003_remove_course_legacy_flag.py`      |
| Изменение поля   | `0004_alter_lesson_order_default.py`     |
| Добавление индекса| `0005_add_index_course_slug.py`         |
| Миграция данных  | `0006_populate_course_slugs.py`          |
| Связь таблиц     | `0007_add_fk_lesson_course.py`           |

##### Структурные миграции (автогенерация)

Стандартный вид после `makemigrations` — не редактировать без причины:

```python
# courses/migrations/0002_add_course_language_field.py

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("courses", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="course",
            name="language",
            field=models.CharField(
                max_length=50,
                choices=[("python", "Python"), ("javascript", "JavaScript")],
                default="python",
            ),
        ),
    ]
```

##### Миграции данных (data migrations) — ручные

Для заполнения, преобразования или переноса данных. Создавать через:

```bash
python manage.py makemigrations courses --empty -n populate_course_slugs
```

Формат:

```python
# courses/migrations/0006_populate_course_slugs.py

from django.db import migrations
from django.utils.text import slugify


def populate_slugs(apps, schema_editor):
    Course = apps.get_model("courses", "Course")
    for course in Course.objects.filter(slug=""):
        course.slug = slugify(course.title)
        course.save(update_fields=["slug"])


def reverse_slugs(apps, schema_editor):
    Course = apps.get_model("courses", "Course")
    Course.objects.all().update(slug="")


class Migration(migrations.Migration):

    dependencies = [
        ("courses", "0005_add_index_course_slug"),
    ]

    operations = [
        migrations.RunPython(populate_slugs, reverse_slugs),
    ]
```

Правила data migrations:
- `apps.get_model()` — ВСЕГДА, никогда не импортировать модель напрямую
- `reverse` функция — ОБЯЗАТЕЛЬНА (откат миграции должен работать)
- `save(update_fields=[...])` — указывать конкретные поля, не сохранять всё
- Если откат невозможен — `reverse=migrations.RunPython.noop` с комментарием почему
- Для массовых обновлений — `bulk_update()` батчами по 500

```python
def populate_defaults(apps, schema_editor):
    Course = apps.get_model("courses", "Course")
    courses = list(Course.objects.filter(level=""))
    for course in courses:
        course.level = "beginner"
    Course.objects.bulk_update(courses, ["level"], batch_size=500)
```

##### Опасные операции — обязательный паттерн

Удаление поля, переименование, изменение типа — всегда в два этапа:

```
# Этап 1: миграция — добавить новое поле, скопировать данные
0007_add_new_field.py
0008_copy_data_to_new_field.py

# Этап 2: (после деплоя и проверки) — удалить старое поле
0009_remove_old_field.py
```

##### Правила миграций — сводка

- Одна миграция = одно логическое изменение
- Не объединять структурные и data-миграции в одном файле
- Не редактировать уже применённые миграции
- `squashmigrations` — только на этапе, когда миграций > 20 в одном приложении
- Перед коммитом: `python manage.py migrate` должен проходить без ошибок
- В CI: `python manage.py migrate --check` (проверка что нет непримененных)

---

#### Запросы к БД — антипаттерны (ЗАПРЕЩЕНО)

```python
# ПЛОХО — N+1 запросов
for course in Course.objects.all():
    print(course.author.username)

# ХОРОШО
for course in Course.objects.select_related("author"):
    print(course.author.username)

# ПЛОХО — запрос в цикле
for user in users:
    user.courses_count = Course.objects.filter(author=user).count()

# ХОРОШО — аннотация
from django.db.models import Count
users = User.objects.annotate(courses_count=Count("courses"))

# ПЛОХО — весь объект когда нужно одно поле
ids = [c.id for c in Course.objects.all()]

# ХОРОШО
ids = list(Course.objects.values_list("id", flat=True))
```

#### Импорты — порядок

```python
# 1. Стандартная библиотека
import os
from datetime import timedelta

# 2. Django
from django.db import models
from django.conf import settings

# 3. Сторонние пакеты
from rest_framework import serializers
from django_filters import FilterSet

# 4. Локальные приложения
from apps.courses.models import Course
```

#### Именование

| Что              | Формат                     | Пример                    |
|------------------|----------------------------|---------------------------|
| Модель           | `PascalCase`, ед. число    | `Course`, `UserProgress`  |
| Поля модели      | `snake_case`               | `created_at`, `is_published` |
| ViewSet          | `*ViewSet`                 | `CourseViewSet`            |
| Сериализатор     | `*ListSerializer`, `*DetailSerializer` | `CourseListSerializer` |
| Permission       | `Is*`                      | `IsAdminOrReadOnly`       |
| Filter           | `*Filter`                  | `CourseFilter`             |
| URL basename     | ед. число                  | `basename="course"`       |
| Related name     | мн. число                  | `related_name="lessons"`  |
| Celery task      | глагол `snake_case`        | `run_user_code`            |
| Тест-класс       | `Test*`                    | `TestCourseViewSet`        |
| Тест-метод       | `test_*`                   | `test_create_course`       |

#### Тесты — ОБЯЗАТЕЛЬНО

Тесты пишутся **при каждой** реализации нового приложения, модели, эндпоинта или изменении существующего поведения. Без тестов код не считается завершённым.

##### Когда писать тесты

- Новая модель → `test_models.py`
- Новый ViewSet / APIView / эндпоинт → `test_views.py`
- Новый сериализатор с кастомной валидацией → `test_serializers.py`
- Исправление бага → тест, воспроизводящий баг

##### Расположение файлов

```
backend/tests/
├── __init__.py
├── auth/
│   ├── __init__.py
│   └── test_views.py
├── courses/
│   ├── __init__.py
│   ├── test_models.py
│   └── test_views.py
└── ...
```

Зеркально повторяет `backend/apps/`. Файл `__init__.py` — обязателен в каждой директории.

##### Базовый класс и структура

```python
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User


class TestCourseViewSet(APITestCase):
    url = reverse("course-list")  # URL как атрибут класса, если используется во всех тестах

    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="TestPass123!",
            role="admin",
        )
        self.student = User.objects.create_user(
            username="student",
            email="student@example.com",
            password="TestPass123!",
        )

    def _auth_as(self, user):
        """Хелпер авторизации — если тесты требуют разных ролей."""
        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_list_success(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
```

##### Правила написания

- Наследоваться от `APITestCase` (DRF), не от `TestCase` (Django)
- Один тест-класс = один ViewSet / одна логическая группа endpoint'ов
- Один тест-метод = один сценарий (не мешать успех и ошибку в одном тесте)
- `setUp()` — создание пользователей и тестовых данных, вызывается перед каждым тестом
- Авторизация через JWT: `RefreshToken.for_user(user)` → `self.client.credentials(HTTP_AUTHORIZATION=...)`
- Если в тестах нужны разные роли — вынести хелпер `_auth_as(self, user)`
- URL через `reverse()`, не хардкодить строки
- Общий URL вынести в атрибут класса: `url = reverse("course-list")`
- Динамические URL (с id/slug) строить в тесте: `reverse("user-detail", kwargs={"id": self.user.id})`

##### Обязательные сценарии для каждого ViewSet

| Действие | Что тестировать |
|---|---|
| list | Успешный запрос, пагинация (проверка `results`), фильтрация если есть |
| retrieve | Успешный запрос, 404 для несуществующего |
| create | Успех с валидными данными, 400 при невалидных, проверка созданного объекта в БД |
| update | Успех, частичное обновление (PATCH), игнорирование read_only полей |
| delete | Успех, проверка удаления из БД |
| permissions | 401 для неавторизованного, 403 для недостаточных прав, успех для корректной роли |
| @action | Каждый кастомный action — успех + ошибочные сценарии |

##### Именование тест-классов и методов

| Что | Формат | Пример |
|---|---|---|
| Тест-класс для ViewSet | `Test<Сущность><Действие>` | `TestCourseList`, `TestCourseCreate` |
| Тест-класс для группы | `Test<Сущность><Область>` | `TestUserMe`, `TestUserPermissions` |
| Тест-метод: успех | `test_<действие>_success` | `test_create_success` |
| Тест-метод: ошибка | `test_<действие>_<причина>` | `test_create_missing_title` |
| Тест-метод: доступ | `test_<действие>_as_<роль>` | `test_list_as_student_forbidden` |
| Тест-метод: доступ | `test_<действие>_unauthenticated` | `test_list_unauthenticated` |

##### Проверки (assertions)

```python
# Статус-код — ВСЕГДА первая проверка
self.assertEqual(response.status_code, status.HTTP_201_CREATED)

# Данные в ответе
self.assertEqual(response.data["username"], "testuser")
self.assertIn("access", response.data)

# Состояние БД после запроса
self.assertTrue(User.objects.filter(username="newuser").exists())
user.refresh_from_db()
self.assertEqual(user.bio, "Обновлено")

# Пагинированный список — данные в response.data["results"]
usernames = [u["username"] for u in response.data["results"]]
self.assertIn("admin", usernames)
self.assertNotIn("inactive", usernames)
```

##### Запуск тестов

После реализации любой фичи — **обязательно** прогнать тесты:

```bash
# Тесты конкретного приложения
python manage.py test tests.courses -v2

# Все тесты проекта
python manage.py test tests -v2
```

Флаг `-v2` — обязателен при прогоне (показывает каждый тест). Все тесты должны проходить перед коммитом.

##### Что НЕ делать в тестах

- Не тестировать стандартное поведение Django/DRF (встроенная пагинация, стандартные валидаторы)
- Не создавать fixtures-файлы — данные создавать в `setUp()`
- Не мокать ORM без крайней необходимости
- Не писать тесты ради покрытия — тестировать бизнес-логику и permissions

---

### Фронтенд (Next.js) — ЗАМОРОЖЕН

> **НЕ трогать фронтенд до особого указания.** Сейчас фокус только на бэкенде.
> Не создавать, не редактировать и не удалять файлы в `frontend/`.

- App Router, страницы в `frontend/src/app/`
- Переиспользуемые компоненты в `frontend/src/components/`
- API-вызовы только через `frontend/src/lib/api.ts`
- Типы в `frontend/src/types/`

### Общее
- Не создавай файлы без необходимости
- Не добавляй фичи сверх того, что просили
- Не пиши комментарии к очевидному коду

## Отметка выполнения в TASKS.md — ОБЯЗАТЕЛЬНО

При завершении реализации любой задачи из [TASKS.md](TASKS.md):
1. Найти соответствующий пункт
2. Заменить `[ ]` на `[x] (YYYY-MM-DD)` с текущей датой
3. Если задача содержит подзадачи — отметить каждую выполненную подзадачу отдельно
4. Если реализована частично — отметить только завершённые подзадачи, родительскую оставить `[ ]`

## Git — коммиты и PR

### Pull Request — ЗАПРЕЩЕНО без разрешения

- **НИКОГДА** не создавать PR без явного разрешения пользователя
- **НИКОГДА** не пушить в remote без явного разрешения
- Перед созданием PR — всегда спросить: в какую ветку, какой заголовок, нужен ли review

### Коммиты — структура и атомарность

Каждый коммит — одно логическое изменение. Не сваливать всё в один коммит.

**Разбивать modified файлы на отдельные коммиты по смыслу:**

```bash
# ПЛОХО — один коммит на всё
git add .
git commit -m "Обновления"

# ХОРОШО — разделить по смыслу
git add backend/apps/courses/models.py backend/apps/courses/migrations/
git commit -m "feat(courses): добавлено поле language в модель Course"

git add backend/apps/courses/serializers.py backend/apps/courses/views.py
git commit -m "feat(courses): добавлена фильтрация курсов по языку"

git add backend/tests/courses/
git commit -m "test(courses): тесты для фильтрации по языку"
```

### Формат commit message

```
<тип>(<область>): краткое описание

- Детали изменения (если нужно)
- Ещё детали

Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>
```

**Типы** (совпадают с категориями changelog):

| Тип        | Когда                                  |
|------------|----------------------------------------|
| `feat`     | Новая функциональность                 |
| `fix`      | Исправление бага                       |
| `refactor` | Рефакторинг без изменения поведения    |
| `docs`     | Документация                           |
| `style`    | Форматирование, стили                  |
| `test`     | Тесты                                  |
| `config`   | Конфигурация, Docker, CI/CD            |
| `remove`   | Удаление кода, файлов                  |

**Область** — модуль или приложение: `courses`, `users`, `auth`, `docker`, `frontend`

### Правила коммитов — сводка

- Один коммит = одно логическое изменение
- Модель + миграция = один коммит
- Сериализатор + view + url = один коммит (если реализуют одну фичу)
- Тесты — отдельный коммит
- Документация — отдельный коммит
- Конфигурация — отдельный коммит
- НЕ коммитить `.env`, секреты, `__pycache__`, `node_modules`
- НЕ использовать `git add .` или `git add -A` — добавлять файлы по именам
- НЕ использовать `--no-verify`, `--force`, `--amend` без разрешения
- Перед коммитом всегда проверять `git diff --staged` — что именно уходит в коммит

## Changelog — ОБЯЗАТЕЛЬНО

При КАЖДОМ изменении кода добавляй запись в файл `changelog` в корне проекта. Формат строгий:

```
## [YYYY-MM-DD] КАТЕГОРИЯ: Краткое описание

- Что конкретно изменено (файл или модуль)
- Что конкретно изменено (файл или модуль)

Автор: claude
```

### Категории (использовать только эти):

| Категория  | Когда использовать                     |
|------------|----------------------------------------|
| FEAT       | Новая функциональность                 |
| FIX        | Исправление бага                       |
| REFACTOR   | Рефакторинг без изменения поведения    |
| DOCS       | Изменения в документации               |
| STYLE      | Форматирование, стили, UI              |
| TEST       | Добавление или изменение тестов        |
| CONFIG     | Конфигурация, Docker, CI/CD, зависимости|
| REMOVE     | Удаление кода, файлов, зависимостей    |

### Пример записи:

```
## [2026-02-13] FEAT: Добавлена модель Course и CRUD API

- Создана модель Course в backend/apps/courses/models.py
- Написаны сериализаторы и ViewSet
- Добавлены маршруты в backend/apps/courses/urls.py
- Добавлена миграция 0001_initial

Автор: claude
```

### Правила:
- Новые записи добавляются В НАЧАЛО файла (последние сверху)
- Одно изменение = одна запись (не группировать разные задачи)
- Дата берётся из текущей даты сессии
- Пункты списка начинаются с глагола в прошедшем времени
- Если изменение затрагивает и фронт и бэк — указать оба
