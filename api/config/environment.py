import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import dotenv_values


class Environment:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.file_values = dotenv_values(base_dir / ".env")

    def string(self, name: str) -> str:
        configured = os.environ.get(name, self.file_values.get(name))
        if configured is None:
            raise ImproperlyConfigured(f"Missing required configuration: {name}")
        return str(configured)

    def boolean(self, name: str) -> bool:
        value = self.string(name).strip().lower()
        if value in {"1", "true", "yes", "on"}:
            return True
        if value in {"0", "false", "no", "off"}:
            return False
        raise ImproperlyConfigured(
            f"Configuration {name} must be a valid boolean, got {value!r}."
        )

    def integer(self, name: str) -> int:
        try:
            return int(self.string(name))
        except ValueError as exc:
            raise ImproperlyConfigured(
                f"Configuration {name} must be an integer."
            ) from exc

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
        "DEBUG": environment.boolean("DJANGO_DEBUG"),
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
        "RAG_DOCS_DIR": environment.path("RAG_DOCS_DIR"),
        "RAG_CHUNKS_PATH": environment.path("RAG_CHUNKS_PATH"),
        "RAG_INDEX_PATH": environment.path("RAG_INDEX_PATH"),
    }
