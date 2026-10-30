from datetime import date, datetime, timezone


def _escape_text(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
        .replace("\r", "\\n")
    )


def _datetime(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build_event_icalendar(
    *,
    uid: str,
    title: str,
    description: str,
    location: str,
    starts_at: datetime | None,
    ends_at: datetime | None,
    starts_on: date | None,
    ends_on: date | None,
) -> str:
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//AI Assistant//Scheduling//EN",
        "CALSCALE:GREGORIAN",
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{_datetime(datetime.now(timezone.utc))}",
        f"SUMMARY:{_escape_text(title)}",
    ]
    if starts_on is not None and ends_on is not None:
        lines.extend(
            [
                f"DTSTART;VALUE=DATE:{starts_on:%Y%m%d}",
                f"DTEND;VALUE=DATE:{ends_on:%Y%m%d}",
            ]
        )
    elif starts_at is not None and ends_at is not None:
        lines.extend(
            [
                f"DTSTART:{_datetime(starts_at)}",
                f"DTEND:{_datetime(ends_at)}",
            ]
        )
    if description:
        lines.append(f"DESCRIPTION:{_escape_text(description)}")
    if location:
        lines.append(f"LOCATION:{_escape_text(location)}")
    lines.extend(["END:VEVENT", "END:VCALENDAR", ""])
    return "\r\n".join(lines)
