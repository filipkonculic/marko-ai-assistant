from datetime import datetime, timedelta

CALENDAR_PROPOSAL_EXAMPLES = """Example 1
Current time: 2026-04-06T10:00:00+02:00; Timezone: Europe/Warsaw
User request: Schedule a design review on April 8, 2026 from 14:00 to 14:45 in Room A.
JSON: {"title":"Design review","description":"","location":"Room A","is_all_day":false,"starts_at":"2026-04-08T14:00:00","ends_at":"2026-04-08T14:45:00","starts_on":null,"ends_on":null}

Example 2
Current time: 2026-04-06T10:00:00+02:00; Timezone: Europe/Warsaw
User request: Add an all-day office closure on April 10, 2026.
JSON: {"title":"Office closure","description":"","location":"","is_all_day":true,"starts_at":null,"ends_at":null,"starts_on":"2026-04-10","ends_on":"2026-04-11"}

Example 3
Current time: 2026-04-06T10:00:00+02:00; Timezone: Europe/Warsaw
User request: Create an event called Quarterly planning.
JSON: {"title":"Quarterly planning","description":"","location":"","is_all_day":false,"starts_at":null,"ends_at":null,"starts_on":null,"ends_on":null}

Example 4
Current time: 2026-04-06T10:00:00+02:00; Timezone: Europe/Warsaw
User request: Schedule a conversation with Ana tomorrow at 9 AM in the office for 30 minutes.
JSON: {"title":"Conversation with Ana","description":"","location":"Office","is_all_day":false,"starts_at":"2026-04-07T09:00:00","ends_at":"2026-04-07T09:30:00","starts_on":null,"ends_on":null}

Example 5
Current time: Monday, 2026-04-06T10:00:00+02:00; Timezone: Europe/Warsaw
User request: Schedule a team sync next Friday at 9 AM for one hour.
JSON: {"title":"Team sync","description":"","location":"","is_all_day":false,"starts_at":"2026-04-10T09:00:00","ends_at":"2026-04-10T10:00:00","starts_on":null,"ends_on":null}"""


def build_calendar_proposal_prompt(
    request: str,
    timezone_name: str,
    now: datetime,
) -> str:
    return f"""Extract one calendar event from the user request.
Return exactly one raw JSON object without Markdown or commentary. Use exactly these keys:
title, description, location, is_all_day, starts_at, ends_at, starts_on, ends_on.
Every key must be present in the object.
Use empty strings for unknown text and null for unknown dates or times.
For a timed event, use local ISO 8601 starts_at/ends_at without a UTC offset and
set starts_on/ends_on to null. The application applies the supplied timezone.
For an all-day event, set is_all_day to true, use YYYY-MM-DD starts_on/ends_on,
set starts_at/ends_at to null, and make ends_on the exclusive following date.
Resolve relative dates from the current time in the supplied timezone.
Never invent a date, time, location, or description not stated by the user.

{CALENDAR_PROPOSAL_EXAMPLES}

Current time: {now.strftime("%A")}, {now.isoformat()}
Timezone: {timezone_name}
Date reference: today={now.date().isoformat()},
tomorrow={(now.date() + timedelta(days=1)).isoformat()},
day after tomorrow={(now.date() + timedelta(days=2)).isoformat()}.
User request: {request}"""
