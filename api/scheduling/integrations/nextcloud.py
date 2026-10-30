from dataclasses import dataclass
from datetime import date, datetime
from http import HTTPStatus
from urllib.parse import quote, urljoin, urlsplit
from xml.etree import ElementTree

import requests

from scheduling.exceptions import NextcloudUnavailableError
from scheduling.integrations.icalendar import build_event_icalendar

DAV = "DAV:"
CALDAV = "urn:ietf:params:xml:ns:caldav"
DISCOVERY_TIMEOUT_SECONDS = 10
CALDAV_TIMEOUT_SECONDS = 10
DISCOVERY_BODY = """<?xml version="1.0" encoding="UTF-8"?>
<d:propfind xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:caldav">
  <d:prop>
    <d:displayname />
    <d:resourcetype />
    <d:current-user-privilege-set />
    <c:supported-calendar-component-set />
  </d:prop>
</d:propfind>
"""


@dataclass(frozen=True)
class CalendarCandidate:
    url: str
    display_name: str


def is_same_server_url(base_url: str, candidate_url: str) -> bool:
    configured = urlsplit(base_url)
    candidate = urlsplit(candidate_url)
    return (candidate.scheme.lower(), candidate.netloc.lower()) == (
        configured.scheme.lower(),
        configured.netloc.lower(),
    )


def create_calendar_event(
    calendar_url: str,
    username: str,
    app_password: str,
    *,
    uid: str,
    title: str,
    description: str,
    location: str,
    starts_at: datetime | None,
    ends_at: datetime | None,
    starts_on: date | None,
    ends_on: date | None,
    verify_ssl: bool,
) -> str:
    event_url = urljoin(f"{calendar_url.rstrip('/')}/", f"{quote(uid, safe='')}.ics")
    body = build_event_icalendar(
        uid=uid,
        title=title,
        description=description,
        location=location,
        starts_at=starts_at,
        ends_at=ends_at,
        starts_on=starts_on,
        ends_on=ends_on,
    )
    try:
        response = requests.put(
            event_url,
            auth=(username, app_password),
            headers={
                "Content-Type": "text/calendar; charset=utf-8",
                "If-None-Match": "*",
            },
            data=body.encode("utf-8"),
            timeout=CALDAV_TIMEOUT_SECONDS,
            verify=verify_ssl,
        )
        if response.status_code == HTTPStatus.PRECONDITION_FAILED:
            return event_url
        response.raise_for_status()
    except requests.RequestException as error:
        raise NextcloudUnavailableError(
            str(error) or error.__class__.__name__
        ) from error
    return event_url


def _is_writable_event_calendar(response: ElementTree.Element) -> bool:
    resource_type = response.find(f".//{{{DAV}}}resourcetype")
    components = response.find(f".//{{{CALDAV}}}supported-calendar-component-set")
    privileges = response.find(f".//{{{DAV}}}current-user-privilege-set")
    is_calendar = (
        resource_type is not None
        and resource_type.find(f"{{{CALDAV}}}calendar") is not None
    )
    supports_events = components is not None and any(
        component.attrib.get("name", "").upper() == "VEVENT" for component in components
    )
    writable = privileges is not None and any(
        privilege.find(f"{{{DAV}}}write") is not None
        or privilege.find(f"{{{DAV}}}write-content") is not None
        or privilege.find(f"{{{DAV}}}all") is not None
        for privilege in privileges.findall(f".//{{{DAV}}}privilege")
    )
    return is_calendar and supports_events and writable


def discover_calendars(
    base_url: str,
    username: str,
    app_password: str,
    *,
    verify_ssl: bool,
) -> tuple[CalendarCandidate, ...]:
    collection_url = (
        f"{base_url.rstrip('/')}/remote.php/dav/calendars/{quote(username, safe='')}/"
    )
    try:
        response = requests.request(
            "PROPFIND",
            collection_url,
            auth=(username, app_password),
            headers={"Depth": "1", "Content-Type": "application/xml; charset=utf-8"},
            data=DISCOVERY_BODY,
            timeout=DISCOVERY_TIMEOUT_SECONDS,
            verify=verify_ssl,
        )
        response.raise_for_status()
        root = ElementTree.fromstring(response.content)
    except (requests.RequestException, ElementTree.ParseError) as error:
        raise NextcloudUnavailableError(
            str(error) or error.__class__.__name__
        ) from error

    calendars = []
    for item in root.findall(f"{{{DAV}}}response"):
        if not _is_writable_event_calendar(item):
            continue
        href = item.findtext(f"{{{DAV}}}href", "").strip()
        if not href:
            continue
        display_name = item.findtext(f".//{{{DAV}}}displayname", "").strip()
        calendars.append(
            CalendarCandidate(
                url=urljoin(f"{base_url.rstrip('/')}/", href),
                display_name=display_name or href.rstrip("/").rsplit("/", 1)[-1],
            )
        )
    return tuple(calendars)
