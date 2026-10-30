import os
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.core.exceptions import ImproperlyConfigured
from dotenv import dotenv_values


class Environment:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.file_values = dotenv_values(base_dir.parent / ".env")

    def string(self, name: str, default: str | None = None) -> str:
        configured = os.environ.get(name, self.file_values.get(name, default))
        if configured is None:
            raise ImproperlyConfigured(f"Missing required configuration: {name}")
        return str(configured)

    def string_list(self, name: str, default: str = "") -> list[str]:
        configured = os.environ.get(name, self.file_values.get(name, default))
        return [item.strip() for item in str(configured).split(",") if item.strip()]

    def boolean(self, name: str, default: str | None = None) -> bool:
        value = os.environ.get(name, self.file_values.get(name, default))
        if value is None:
            raise ImproperlyConfigured(f"Missing required configuration: {name}")
        value = str(value).strip().lower()
        if value in {"1", "true", "yes", "on"}:
            return True
        if value in {"0", "false", "no", "off"}:
            return False
        raise ImproperlyConfigured(
            f"Configuration {name} must be a valid boolean, got {value!r}."
        )

    def integer(self, name: str, default: str | None = None) -> int:
        try:
            value = os.environ.get(name, self.file_values.get(name, default))
            if value is None:
                raise ImproperlyConfigured(f"Missing required configuration: {name}")
            return int(value)
        except ValueError as exc:
            raise ImproperlyConfigured(
                f"Configuration {name} must be an integer."
            ) from exc

    def positive_integer(self, name: str, default: str | None = None) -> int:
        value = self.integer(name, default)
        if value <= 0:
            raise ImproperlyConfigured(f"Configuration {name} must be positive.")
        return value

    def timezone_name(self, name: str, default: str | None = None) -> str:
        value = self.string(name, default)
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ImproperlyConfigured(
                f"Configuration {name} must be a valid IANA timezone."
            ) from exc
        return value

    def number(self, name: str) -> float:
        try:
            return float(self.string(name))
        except ValueError as exc:
            raise ImproperlyConfigured(
                f"Configuration {name} must be a number."
            ) from exc

    def optional_number(self, name: str) -> float | None:
        value = self.string(name).strip().lower()
        if value in {"", "none", "null"}:
            return None
        try:
            return float(value)
        except ValueError as exc:
            raise ImproperlyConfigured(
                f"Configuration {name} must be a number or null."
            ) from exc

    def path(self, name: str) -> Path:
        path = Path(self.string(name))
        return path if path.is_absolute() else self.base_dir / path


def load_static_configuration(base_dir: Path) -> dict:
    environment = Environment(base_dir)
    return {
        "SECRET_KEY": environment.string("DJANGO_SECRET_KEY"),
        "CONFIG_ENCRYPTION_KEY": environment.string("CONFIG_ENCRYPTION_KEY"),
        "NEXTCLOUD_BASE_URL": environment.string("NEXTCLOUD_BASE_URL", "").rstrip("/"),
        "NEXTCLOUD_VERIFY_SSL": environment.boolean("NEXTCLOUD_VERIFY_SSL", "true"),
        "CALENDAR_TIME_ZONE": environment.timezone_name(
            "CALENDAR_TIME_ZONE", "Europe/Warsaw"
        ),
        "CALENDAR_DEFAULT_DURATION_MINUTES": environment.positive_integer(
            "CALENDAR_DEFAULT_DURATION_MINUTES", "60"
        ),
        "DEBUG": environment.boolean("DJANGO_DEBUG"),
        "ALLOWED_HOSTS": environment.string_list(
            "DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver"
        ),
        "CSRF_TRUSTED_ORIGINS": environment.string_list("DJANGO_CSRF_TRUSTED_ORIGINS"),
        "SECURE_SSL_REDIRECT": environment.boolean(
            "DJANGO_SECURE_SSL_REDIRECT", "false"
        ),
        "SESSION_COOKIE_SECURE": environment.boolean(
            "DJANGO_SESSION_COOKIE_SECURE", "false"
        ),
        "SESSION_COOKIE_AGE": environment.integer("DJANGO_SESSION_COOKIE_AGE", "28800"),
        "SESSION_SAVE_EVERY_REQUEST": environment.boolean(
            "DJANGO_SESSION_SAVE_EVERY_REQUEST", "true"
        ),
        "CSRF_COOKIE_SECURE": environment.boolean("DJANGO_CSRF_COOKIE_SECURE", "false"),
        "EMAIL_HOST": environment.string("EMAIL_HOST"),
        "EMAIL_PORT": environment.integer("EMAIL_PORT"),
        "DEFAULT_FROM_EMAIL": environment.string("DEFAULT_FROM_EMAIL"),
        "FRONTEND_BASE_URL": environment.string("FRONTEND_BASE_URL").rstrip("/"),
        "PASSWORD_RESET_TIMEOUT": environment.integer("PASSWORD_RESET_TIMEOUT", "3600"),
        "SECURE_HSTS_SECONDS": environment.integer("DJANGO_SECURE_HSTS_SECONDS", "0"),
        "SECURE_HSTS_INCLUDE_SUBDOMAINS": environment.boolean(
            "DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS", "false"
        ),
        "SECURE_HSTS_PRELOAD": environment.boolean(
            "DJANGO_SECURE_HSTS_PRELOAD", "false"
        ),
        "DATABASES": {
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": environment.string("DB_NAME"),
                "USER": environment.string("DB_USER"),
                "PASSWORD": environment.string("DB_PASSWORD"),
                "HOST": environment.string("DB_HOST"),
                "PORT": environment.integer("DB_PORT"),
            }
        },
    }
