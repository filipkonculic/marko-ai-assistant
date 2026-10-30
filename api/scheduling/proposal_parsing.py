import json
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from django.conf import settings
from django.utils import timezone

from assistant.exceptions import LanguageModelResponseError


@dataclass(frozen=True)
class CalendarProposalValues:
    title: str
    description: str
    location: str
    is_all_day: bool
    starts_at: datetime | None
    ends_at: datetime | None
    starts_on: date | None
    ends_on: date | None


def _optional_text(value, *, max_length: int | None = None) -> str:
    if value in (None, ""):
        return ""
    if not isinstance(value, str):
        raise LanguageModelResponseError
    result = value.strip()
    if max_length is not None and len(result) > max_length:
        raise LanguageModelResponseError
    return result


def _optional_date(value) -> date | None:
    if value in (None, ""):
        return None
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise LanguageModelResponseError from error


def _optional_datetime(value, timezone_info: ZoneInfo) -> datetime | None:
    if value in (None, ""):
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError as error:
        raise LanguageModelResponseError from error
    if timezone.is_naive(parsed):
        parsed = parsed.replace(tzinfo=timezone_info)
    return parsed.astimezone(timezone_info)


def parse_calendar_proposal_with_initial_values(
    raw_output: str,
) -> tuple[CalendarProposalValues, dict]:
    try:
        data = json.loads(raw_output)
    except (TypeError, json.JSONDecodeError) as error:
        raise LanguageModelResponseError from error
    if not isinstance(data, dict) or not isinstance(data.get("is_all_day"), bool):
        raise LanguageModelResponseError

    timezone_info = ZoneInfo(settings.CALENDAR_TIME_ZONE)
    is_all_day = data["is_all_day"]
    starts_at = ends_at = None
    starts_on = ends_on = None
    if is_all_day:
        starts_on = _optional_date(data.get("starts_on"))
        ends_on = _optional_date(data.get("ends_on"))
        if starts_on is not None and ends_on is None:
            ends_on = starts_on + timedelta(days=1)
        elif starts_on is None:
            ends_on = None
        if starts_on is not None and ends_on <= starts_on:
            raise LanguageModelResponseError
    else:
        starts_at = _optional_datetime(data.get("starts_at"), timezone_info)
        ends_at = _optional_datetime(data.get("ends_at"), timezone_info)
        if starts_at is not None and ends_at is None:
            ends_at = starts_at + timedelta(
                minutes=settings.CALENDAR_DEFAULT_DURATION_MINUTES
            )
        elif starts_at is None:
            ends_at = None
        if starts_at is not None and ends_at <= starts_at:
            raise LanguageModelResponseError

    values = CalendarProposalValues(
        title=_optional_text(data.get("title"), max_length=255),
        description=_optional_text(data.get("description")),
        location=_optional_text(data.get("location"), max_length=500),
        is_all_day=is_all_day,
        starts_at=starts_at,
        ends_at=ends_at,
        starts_on=starts_on,
        ends_on=ends_on,
    )
    return values, data


def parse_calendar_proposal(raw_output: str) -> CalendarProposalValues:
    values, _ = parse_calendar_proposal_with_initial_values(raw_output)
    return values
