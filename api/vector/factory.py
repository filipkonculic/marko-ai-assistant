from pathlib import Path

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from vector.base import VectorStore
from vector.configuration import VectorStoreConfiguration
from vector.numpy import NumpyVectorStore
from vector.pgvector import PgVectorStore


def _numpy_index_path(storage_identifier: str) -> Path:
    if (
        not storage_identifier
        or storage_identifier in {".", ".."}
        or Path(storage_identifier).name != storage_identifier
    ):
        raise ImproperlyConfigured(
            "Identifikator NumPy pohrane mora biti naziv fajla bez putanje."
        )
    return settings.VECTOR_INDEX_ROOT / storage_identifier


def create_vector_store(configuration: VectorStoreConfiguration) -> VectorStore:
    if configuration.implementation == "numpy":
        return NumpyVectorStore(_numpy_index_path(configuration.storage_identifier))
    if configuration.implementation == "pgvector":
        return PgVectorStore(configuration.storage_identifier)
    raise ImproperlyConfigured(
        f"Vektorska pohrana {configuration.implementation!r} nije implementirana."
    )
