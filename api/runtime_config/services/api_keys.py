from common.encryption import SecretDecryptionError, decrypt_secret, encrypt_secret
from runtime_config.exceptions import APIKeyDecryptionError


def encrypt_api_key(api_key: str) -> str:
    return encrypt_secret(api_key)


def decrypt_api_key(encrypted_api_key: str) -> str:
    try:
        return decrypt_secret(encrypted_api_key)
    except SecretDecryptionError as error:
        raise APIKeyDecryptionError(
            "API ključ endpointa nije moguće dešifrirati."
        ) from error
