from functools import lru_cache

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


class SecretDecryptionError(Exception):
    pass


@lru_cache(maxsize=1)
def _cipher() -> Fernet:
    try:
        return Fernet(settings.CONFIG_ENCRYPTION_KEY)
    except (TypeError, ValueError) as error:
        raise ImproperlyConfigured(
            "CONFIG_ENCRYPTION_KEY must be a valid Fernet key."
        ) from error


def encrypt_secret(value: str) -> str:
    if not value:
        return ""
    return _cipher().encrypt(value.encode("utf-8")).decode("ascii")


def decrypt_secret(value: str) -> str:
    if not value:
        return ""
    try:
        return _cipher().decrypt(value.encode("ascii")).decode("utf-8")
    except (InvalidToken, UnicodeError) as error:
        raise SecretDecryptionError("Stored secret could not be decrypted.") from error
