from dataclasses import dataclass
from datetime import datetime

import requests
from django.utils import timezone

from runtime_config.models import LLMEndpoint
from runtime_config.exceptions import APIKeyDecryptionError
from runtime_config.services.api_keys import decrypt_api_key


ENDPOINT_CHECK_TIMEOUT_SECONDS = 5


@dataclass(frozen=True)
class LLMEndpointCheckResult:
    available: bool
    models: tuple[str, ...]
    error: str
    checked_at: datetime


def _authorization_headers(endpoint: LLMEndpoint) -> dict[str, str]:
    if not endpoint.encrypted_api_key:
        return {}
    return {
        "Authorization": f"Bearer {decrypt_api_key(endpoint.encrypted_api_key)}"
    }


def _model_ids(response) -> tuple[str, ...]:
    payload = response.json()
    data = payload.get("data")
    if not isinstance(data, list):
        raise ValueError("Endpoint je vratio neispravnu listu modela.")
    model_ids = {
        item["id"]
        for item in data
        if isinstance(item, dict)
        and isinstance(item.get("id"), str)
        and item["id"].strip()
    }
    return tuple(sorted(model_ids))


def check_llm_endpoint(endpoint: LLMEndpoint) -> LLMEndpointCheckResult:
    checked_at = timezone.now()
    try:
        response = requests.get(
            f"{endpoint.base_url.rstrip('/')}/models",
            headers=_authorization_headers(endpoint),
            timeout=ENDPOINT_CHECK_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        models = _model_ids(response)
    except (
        APIKeyDecryptionError,
        requests.RequestException,
        ValueError,
        TypeError,
    ) as error:
        message = str(error)[:1000] or error.__class__.__name__
        LLMEndpoint.objects.filter(pk=endpoint.pk).update(
            last_check_status=LLMEndpoint.CheckStatus.UNAVAILABLE,
            last_checked_at=checked_at,
            last_check_error=message,
        )
        return LLMEndpointCheckResult(
            available=False,
            models=(),
            error=message,
            checked_at=checked_at,
        )

    LLMEndpoint.objects.filter(pk=endpoint.pk).update(
        last_check_status=LLMEndpoint.CheckStatus.AVAILABLE,
        last_checked_at=checked_at,
        last_check_error="",
    )
    return LLMEndpointCheckResult(
        available=True,
        models=models,
        error="",
        checked_at=checked_at,
    )
