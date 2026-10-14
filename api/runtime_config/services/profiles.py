from django.db import transaction

from accounts.models import User
from runtime_config.models import ConfigurationProfile, Functionality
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
    profile = ConfigurationProfile.objects.create(
        functionality=locked_functionality,
        name=name,
        description=description,
    )
    create_empty_draft_revision(profile, user)
    return profile


def update_configuration_profile(
    profile: ConfigurationProfile,
    changes: dict,
) -> ConfigurationProfile:
    for field, value in changes.items():
        setattr(profile, field, value)
    if changes:
        profile.save(update_fields=[*sorted(changes), "updated_at"])
    return profile
