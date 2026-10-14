from django.core.exceptions import ValidationError
from django.db import transaction

from runtime_config.models import ConfigurationRevision, LLMEndpoint
from runtime_config.services.api_keys import encrypt_api_key


def _used_by_active_revision(field: str, object_id: int) -> bool:
    return ConfigurationRevision.objects.filter(
        **{
            f"{field}_id": object_id,
            "current_for_configurations__active_for_functionalities__isnull": False,
        }
    ).exists()


def _ensure_deactivation_is_safe(instance, changes: dict, revision_field: str) -> None:
    if (
        instance.is_active
        and changes.get("is_active") is False
        and _used_by_active_revision(revision_field, instance.pk)
    ):
        raise ValidationError(
            {
                "is_active": [
                    "Resurs koji koristi aktivna konfiguracija ne može biti onemogućen."
                ]
            }
        )


def _apply_changes(instance, changes: dict):
    for field, value in changes.items():
        setattr(instance, field, value)
    if changes:
        update_fields = sorted(changes)
        if any(field.name == "updated_at" for field in instance._meta.fields):
            update_fields.append("updated_at")
        instance.save(update_fields=update_fields)
    return instance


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
    _ensure_deactivation_is_safe(locked, changes, "llm_endpoint")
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
