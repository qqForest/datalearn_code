import os

from .base import *  # noqa: F401, F403

DEBUG = True

# В dev разрешаем все origins для удобства
CORS_ALLOW_ALL_ORIGINS = True

# Если DATABASE_URL не задан — используем SQLite для локальной разработки
if not os.environ.get("DATABASE_URL"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
