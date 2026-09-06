from pathlib import Path

from config.environment import load_static_configuration


BASE_DIR = Path(__file__).resolve().parent.parent

globals().update(load_static_configuration(BASE_DIR))

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]

INSTALLED_APPS = [
    "assistant",
    "knowledge",
    "rag",
    "vector",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"
TEMPLATES = []
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {
        "assistant": {"handlers": ["console"], "level": "INFO"},
        "rag": {"handlers": ["console"], "level": "INFO"},
        "vector": {"handlers": ["console"], "level": "INFO"},
    },
}
