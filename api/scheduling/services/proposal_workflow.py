from django.conf import settings
from django.db import transaction
from django.utils import timezone

from common.encryption import SecretDecryptionError, decrypt_secret
from scheduling.exceptions import (
    CalendarAccountConfigurationError,
    CalendarProposalStateError,
    CalendarProposalValidationError,
    NextcloudUnavailableError,
)
from scheduling.integrations import create_calendar_event, is_same_server_url
from scheduling.models import CalendarEventProposal, NextcloudCalendarAccount

CANCELLABLE_STATUSES = {
    CalendarEventProposal.Status.DRAFT,
    CalendarEventProposal.Status.FAILED,
}
SUBMITTABLE_STATUSES = {
    CalendarEventProposal.Status.DRAFT,
    CalendarEventProposal.Status.SUBMITTING,
    CalendarEventProposal.Status.FAILED,
}


@transaction.atomic
def update_calendar_proposal(
    proposal: CalendarEventProposal,
    values: dict,
) -> CalendarEventProposal:
    proposal = CalendarEventProposal.objects.select_for_update().get(pk=proposal.pk)
    if proposal.status != CalendarEventProposal.Status.DRAFT:
        raise CalendarProposalStateError("Prijedlog više nije moguće mijenjati.")
    for field, value in values.items():
        setattr(proposal, field, value)
    proposal.save(update_fields=[*values, "updated_at"])
    return proposal


def _validate_for_submission(proposal: CalendarEventProposal) -> None:
    if not proposal.title.strip():
        raise CalendarProposalValidationError("Događaj mora imati naziv.")
    if proposal.is_all_day:
        if proposal.starts_on is None or proposal.ends_on is None:
            raise CalendarProposalValidationError(
                "Cjelodnevni događaj mora imati početni i završni datum."
            )
    elif proposal.starts_at is None or proposal.ends_at is None:
        raise CalendarProposalValidationError(
            "Događaj mora imati vrijeme početka i završetka."
        )


@transaction.atomic
def _begin_submission(proposal: CalendarEventProposal) -> CalendarEventProposal:
    proposal = CalendarEventProposal.objects.select_for_update().get(pk=proposal.pk)
    if proposal.status not in SUBMITTABLE_STATUSES:
        raise CalendarProposalStateError("Prijedlog nije moguće potvrditi.")
    _validate_for_submission(proposal)
    if (
        proposal.status != CalendarEventProposal.Status.SUBMITTING
        or proposal.error_code
    ):
        proposal.status = CalendarEventProposal.Status.SUBMITTING
        proposal.error_code = ""
        proposal.save(update_fields=["status", "error_code", "updated_at"])
    return proposal


def _calendar_account(proposal: CalendarEventProposal) -> NextcloudCalendarAccount:
    try:
        account = proposal.user.nextcloud_calendar_account
    except NextcloudCalendarAccount.DoesNotExist as error:
        raise CalendarAccountConfigurationError(
            "Korisnički Nextcloud kalendar nije konfigurisan."
        ) from error
    if not settings.NEXTCLOUD_BASE_URL or not is_same_server_url(
        settings.NEXTCLOUD_BASE_URL,
        account.calendar_url,
    ):
        raise CalendarAccountConfigurationError(
            "Odabrani kalendar ne pripada konfigurisanom Nextcloud serveru."
        )
    return account


def _mark_submission_failed(
    proposal: CalendarEventProposal,
    error: Exception,
) -> None:
    CalendarEventProposal.objects.filter(
        pk=proposal.pk,
        status=CalendarEventProposal.Status.SUBMITTING,
    ).update(
        status=CalendarEventProposal.Status.FAILED,
        error_code=error.__class__.__name__[:100],
        updated_at=timezone.now(),
    )


def confirm_calendar_proposal(
    proposal: CalendarEventProposal,
) -> CalendarEventProposal:
    if proposal.status not in SUBMITTABLE_STATUSES:
        raise CalendarProposalStateError("Prijedlog nije moguće potvrditi.")
    account = _calendar_account(proposal)
    try:
        app_password = decrypt_secret(account.encrypted_app_password)
    except SecretDecryptionError as error:
        raise CalendarAccountConfigurationError(
            "App password nije moguće dešifrovati."
        ) from error

    proposal = _begin_submission(proposal)
    try:
        event_url = create_calendar_event(
            account.calendar_url,
            account.username,
            app_password,
            uid=str(proposal.external_uid),
            title=proposal.title,
            description=proposal.description,
            location=proposal.location,
            starts_at=proposal.starts_at,
            ends_at=proposal.ends_at,
            starts_on=proposal.starts_on,
            ends_on=proposal.ends_on,
            verify_ssl=settings.NEXTCLOUD_VERIFY_SSL,
        )
    except NextcloudUnavailableError as error:
        _mark_submission_failed(proposal, error)
        raise

    now = timezone.now()
    CalendarEventProposal.objects.filter(
        pk=proposal.pk,
        status=CalendarEventProposal.Status.SUBMITTING,
    ).update(
        status=CalendarEventProposal.Status.CREATED,
        approved_at=now,
        external_url=event_url,
        destination_calendar_display_name=account.calendar_display_name,
        updated_at=now,
    )
    return CalendarEventProposal.objects.get(pk=proposal.pk)


@transaction.atomic
def cancel_calendar_proposal(
    proposal: CalendarEventProposal,
) -> CalendarEventProposal:
    proposal = CalendarEventProposal.objects.select_for_update().get(pk=proposal.pk)
    if proposal.status not in CANCELLABLE_STATUSES:
        raise CalendarProposalStateError("Prijedlog nije moguće otkazati.")
    proposal.status = CalendarEventProposal.Status.CANCELLED
    proposal.save(update_fields=["status", "updated_at"])
    return proposal
