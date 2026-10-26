from dataclasses import dataclass
from datetime import datetime

import requests
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from runtime_config.exceptions import APIKeyDecryptionError
from runtime_config.models import ConfigurationRevision, LLMEndpoint
from runtime_config.services.api_keys import decrypt_api_key, encrypt_api_key

ENDPOINT_CHECK_TIMEOUT_SECONDS = 5


@dataclass(frozen=True)
class LLMEndpointCheckResult:
    available: bool
    models: tuple[str, ...]
    error: str
    checked_at: datetime


def _used_by_active_revision(endpoint_id: int) -> bool:
    return (
        ConfigurationRevision.objects.filter(
            llm_endpoint_id=endpoint_id,
        )
        .filter(
            Q(current_for_configurations__active_for_functionalities__isnull=False)
            | Q(status=ConfigurationRevision.Status.PROCESSING)
        )
        .exists()
    )


def _ensure_deactivation_is_safe(endpoint: LLMEndpoint, changes: dict) -> None:
    if (
        endpoint.is_active
        and changes.get("is_active") is False
        and _used_by_active_revision(endpoint.pk)
    ):
        raise ValidationError(
            {
                "is_active": [
                    "Resurs koji koristi aktivna konfiguracija ne može biti onemogućen."
                ]
            }
        )


def _apply_changes(endpoint: LLMEndpoint, changes: dict) -> LLMEndpoint:
    for field, value in changes.items():
        setattr(endpoint, field, value)
    if changes:
        endpoint.save(update_fields=[*sorted(changes), "updated_at"])
    return endpoint


def create_llm_endpoint(values: dict) -> LLMEndpoint:
    values = dict(values)
    api_key = values.pop("api_key", "")
    return LLMEndpoint.objects.create(
        encrypted_api_key=encrypt_api_key(api_key),
        **values,
    )


@transaction.atomic
def update_llm_endpoint(endpoint: LLMEndpoint, changes: dict) -> LLMEndpoint:
    locked = LLMEndpoint.objects.select_for_update().get(pk=endpoint.pk)
    changes = dict(changes)
    api_key_changed = "api_key" in changes
    if "api_key" in changes:
        changes["encrypted_api_key"] = encrypt_api_key(changes.pop("api_key"))
    _ensure_deactivation_is_safe(locked, changes)
    if api_key_changed or (
        "base_url" in changes and changes["base_url"] != locked.base_url
    ):
        changes = {
            **changes,
            "last_check_status": LLMEndpoint.CheckStatus.UNKNOWN,
            "last_checked_at": None,
            "last_check_error": "",
        }
    return _apply_changes(locked, changes)


@transaction.atomic
def deactivate_llm_endpoint(endpoint: LLMEndpoint) -> None:
    locked = LLMEndpoint.objects.select_for_update().get(pk=endpoint.pk)
    _ensure_deactivation_is_safe(locked, {"is_active": False})
    locked.is_active = False
    locked.save(update_fields=["is_active", "updated_at"])


def _authorization_headers(endpoint: LLMEndpoint) -> dict[str, str]:
    if not endpoint.encrypted_api_key:
        return {}
    return {"Authorization": f"Bearer {decrypt_api_key(endpoint.encrypted_api_key)}"}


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
