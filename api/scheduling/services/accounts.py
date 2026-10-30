from django.conf import settings
from django.db import transaction

from accounts.models import User
from common.encryption import SecretDecryptionError, decrypt_secret, encrypt_secret
from scheduling.exceptions import (
    CalendarAccountConfigurationError,
    NextcloudUnavailableError,
)
from scheduling.integrations import CalendarCandidate, discover_calendars
from scheduling.models import NextcloudCalendarAccount


@transaction.atomic
def save_calendar_account(
    user: User,
    values: dict,
) -> NextcloudCalendarAccount:
    changes = dict(values)
    password_changed = "app_password" in changes
    if password_changed:
        changes["encrypted_app_password"] = encrypt_secret(changes.pop("app_password"))
    account, created = (
        NextcloudCalendarAccount.objects.select_for_update().get_or_create(
            user=user,
            defaults=changes,
        )
    )
    if created:
        return account
    for field, value in changes.items():
        setattr(account, field, value)
    update_fields = list(changes)
    if update_fields:
        account.save(update_fields=sorted(set(update_fields)))
    return account


def check_calendar_account(
    account: NextcloudCalendarAccount | None,
    *,
    username: str,
    app_password: str = "",
) -> tuple[CalendarCandidate, ...]:
    if not settings.NEXTCLOUD_BASE_URL:
        raise CalendarAccountConfigurationError("Nextcloud server nije konfigurisan.")
    encrypted_password = account.encrypted_app_password if account else ""
    if not app_password and not encrypted_password:
        raise CalendarAccountConfigurationError("App password nije konfigurisan.")
    try:
        password = app_password or decrypt_secret(encrypted_password)
        calendars = discover_calendars(
            settings.NEXTCLOUD_BASE_URL,
            username,
            password,
            verify_ssl=settings.NEXTCLOUD_VERIFY_SSL,
        )
    except (SecretDecryptionError, NextcloudUnavailableError) as error:
        if isinstance(error, SecretDecryptionError):
            raise CalendarAccountConfigurationError(
                "App password nije moguće dešifrovati."
            ) from error
        raise
    return calendars
