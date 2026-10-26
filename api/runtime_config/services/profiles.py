from django.db import transaction

from accounts.models import User
from runtime_config.exceptions import (
    ConfigurationProfileDeactivationError,
    FunctionalityUnavailableError,
)
from runtime_config.models import (
    ConfigurationProfile,
    ConfigurationRevision,
    Functionality,
)
from runtime_config.services.revisions import create_empty_draft_revision


@transaction.atomic
def create_configuration_profile(
    functionality: Functionality,
    *,
    name: str,
    description: str = "",
    user: User,
) -> ConfigurationProfile:
    locked_functionality = Functionality.objects.select_for_update().get(
        pk=functionality.pk
    )
    if not locked_functionality.is_active:
        raise FunctionalityUnavailableError("Funkcionalnost nije aktivna.")
    profile = ConfigurationProfile.objects.create(
        functionality=locked_functionality,
        name=name,
        description=description,
    )
    create_empty_draft_revision(profile, user)
    return profile


@transaction.atomic
def update_configuration_profile(
    profile: ConfigurationProfile,
    changes: dict,
) -> ConfigurationProfile:
    profile = ConfigurationProfile.objects.select_for_update().get(pk=profile.pk)
    if not profile.is_active:
        raise ConfigurationProfileDeactivationError(
            "Konfiguracijski profil nije aktivan."
        )
    for field, value in changes.items():
        setattr(profile, field, value)
    if changes:
        profile.save(update_fields=[*sorted(changes), "updated_at"])
    return profile


@transaction.atomic
def deactivate_configuration_profile(profile: ConfigurationProfile) -> None:
    locked_profile = ConfigurationProfile.objects.select_for_update().get(pk=profile.pk)
    functionality = Functionality.objects.select_for_update().get(
        pk=locked_profile.functionality_id
    )
    if functionality.active_configuration_id == locked_profile.pk:
        raise ConfigurationProfileDeactivationError(
            "Aktivni konfiguracijski profil nije moguće deaktivirati."
        )
    if locked_profile.revisions.filter(
        status=ConfigurationRevision.Status.PROCESSING
    ).exists():
        raise ConfigurationProfileDeactivationError(
            "Profil nije moguće deaktivirati dok je aktivacija revizije u toku."
        )
    locked_profile.is_active = False
    locked_profile.save(update_fields=["is_active", "updated_at"])
