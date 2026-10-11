from functools import lru_cache

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from runtime_config.exceptions import APIKeyDecryptionError


@lru_cache(maxsize=1)
def _cipher() -> Fernet:
    try:
        return Fernet(settings.CONFIG_ENCRYPTION_KEY)
    except (TypeError, ValueError) as error:
        raise ImproperlyConfigured(
            "CONFIG_ENCRYPTION_KEY must be a valid Fernet key."
        ) from error


def encrypt_api_key(api_key: str) -> str:
    if not api_key:
        return ""
    return _cipher().encrypt(api_key.encode("utf-8")).decode("ascii")


def decrypt_api_key(encrypted_api_key: str) -> str:
    if not encrypted_api_key:
        return ""
    try:
        return _cipher().decrypt(encrypted_api_key.encode("ascii")).decode("utf-8")
    except (InvalidToken, UnicodeError) as error:
        raise APIKeyDecryptionError(
            "API ključ endpointa nije moguće dešifrirati."
        ) from error
