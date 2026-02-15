# Docker — запуск и разработка

## Требования

- Docker 24+
- Docker Compose v2

## Быстрый старт

Поднять все сервисы одной командой:

```bash
docker compose up --build
```

После запуска:

| Сервис   | URL                          |
|----------|------------------------------|
| Фронтенд | http://localhost:3000        |
| API       | http://localhost:8000/api/   |
| Nginx     | http://localhost (проксирует всё) |
| PostgreSQL| localhost:5432               |
| Redis     | localhost:6379               |

## Основные команды

### Запуск

```bash
# Все сервисы (с пересборкой)
docker compose up --build

# В фоне
docker compose up -d --build

# Только бэкенд + БД (без фронта)
docker compose up db redis backend celery
```

Для выполнения пользовательского кода (POST /api/run-code/) Celery-воркеру нужен доступ к Docker: в `docker-compose.yml` для сервиса `celery` смонтирован сокет `/var/run/docker.sock`. На Linux это работает «из коробки»; на Windows без WSL2 запуск кода в песочнице может требовать отдельной настройки или запуска воркера в среде с Docker.

### Остановка

```bash
# Остановить все
docker compose down

# Остановить и удалить volumes (очистить БД)
docker compose down -v
```

### Логи

```bash
# Все сервисы
docker compose logs -f

# Конкретный сервис
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f celery
```

## Django-команды

```bash
# Миграции
docker compose exec backend python manage.py makemigrations
docker compose exec backend python manage.py migrate

# Создать суперпользователя
docker compose exec backend python manage.py createsuperuser

# Django shell
docker compose exec backend python manage.py shell

# Сбор статики
docker compose exec backend python manage.py collectstatic --noinput
```

## Тесты

```bash
# Все тесты бэкенда
docker compose exec backend python manage.py test tests/

# Тесты конкретного модуля
docker compose exec backend python manage.py test tests/users/
docker compose exec backend python manage.py test tests/courses/
```

## БД

```bash
# Подключиться к PostgreSQL
docker compose exec db psql -U datalearn -d datalearn

# Дамп базы
docker compose exec db pg_dump -U datalearn datalearn > backup.sql

# Восстановить базу
docker compose exec -T db psql -U datalearn datalearn < backup.sql
```

## Разработка без Docker

Если нужно запускать бэкенд или фронт локально (не в контейнере), но использовать БД и Redis из Docker:

```bash
# Поднять только инфраструктуру
docker compose up db redis

# Бэкенд локально
cd backend
pip install -r requirements.txt
export DATABASE_URL=postgres://datalearn:datalearn_secret@localhost:5432/datalearn
export REDIS_URL=redis://localhost:6379/0
export DJANGO_SETTINGS_MODULE=config.settings.dev
python manage.py runserver

# Фронтенд локально (в другом терминале)
cd frontend
npm install
npm run dev
```

## Переменные окружения

Для продакшена создайте `.env` в корне проекта:

```env
DEBUG=0
SECRET_KEY=your-production-secret-key
DATABASE_URL=postgres://user:pass@db:5432/datalearn
REDIS_URL=redis://redis:6379/0
ALLOWED_HOSTS=your-domain.com
CORS_ALLOWED_ORIGINS=https://your-domain.com
```

И замените в `docker-compose.yml`:

```yaml
env_file:
  - .env
```

## Решение проблем

**Порт занят:**
```bash
# Проверить что занимает порт
lsof -i :8000
lsof -i :3000
```

**Пересобрать контейнер с нуля:**
```bash
docker compose build --no-cache backend
```

**Сбросить БД полностью:**
```bash
docker compose down -v
docker compose up --build
```
