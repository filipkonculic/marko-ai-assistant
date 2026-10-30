from datetime import date, datetime, timezone
from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from scheduling.integrations.icalendar import build_event_icalendar
from scheduling.integrations.nextcloud import create_calendar_event


class ICalendarEventTests(SimpleTestCase):
    def test_builds_timed_event_and_escapes_text(self):
        body = build_event_icalendar(
            uid="event-1",
            title="Plan, sedmice",
            description="Prvi red\nDrugi red",
            location="Sala; 1",
            starts_at=datetime(2026, 10, 28, 8, tzinfo=timezone.utc),
            ends_at=datetime(2026, 10, 28, 9, tzinfo=timezone.utc),
            starts_on=None,
            ends_on=None,
        )

        self.assertIn("UID:event-1\r\n", body)
        self.assertIn("SUMMARY:Plan\\, sedmice\r\n", body)
        self.assertIn("DESCRIPTION:Prvi red\\nDrugi red\r\n", body)
        self.assertIn("LOCATION:Sala\\; 1\r\n", body)
        self.assertIn("DTSTART:20261028T080000Z\r\n", body)
        self.assertIn("DTEND:20261028T090000Z\r\n", body)

    def test_builds_all_day_event_with_exclusive_end_date(self):
        body = build_event_icalendar(
            uid="event-2",
            title="Odmor",
            description="",
            location="",
            starts_at=None,
            ends_at=None,
            starts_on=date(2026, 10, 28),
            ends_on=date(2026, 10, 29),
        )

        self.assertIn("DTSTART;VALUE=DATE:20261028\r\n", body)
        self.assertIn("DTEND;VALUE=DATE:20261029\r\n", body)

    @patch("scheduling.integrations.nextcloud.requests.put")
    def test_puts_event_to_stable_resource_url(self, put):
        put.return_value = Mock()

        event_url = create_calendar_event(
            "http://nextcloud.test/calendars/user/personal/",
            "user",
            "password",
            uid="stable-event-id",
            title="Sastanak",
            description="",
            location="",
            starts_at=datetime(2026, 10, 28, 8, tzinfo=timezone.utc),
            ends_at=datetime(2026, 10, 28, 9, tzinfo=timezone.utc),
            starts_on=None,
            ends_on=None,
            verify_ssl=False,
        )

        self.assertEqual(
            event_url,
            "http://nextcloud.test/calendars/user/personal/stable-event-id.ics",
        )
        self.assertEqual(put.call_args.kwargs["headers"]["If-None-Match"], "*")
        put.return_value.raise_for_status.assert_called_once_with()
