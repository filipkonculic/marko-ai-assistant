from datetime import datetime
from zoneinfo import ZoneInfo

from django.test import SimpleTestCase

from scheduling.prompts import build_calendar_proposal_prompt


class CalendarProposalPromptTests(SimpleTestCase):
    def test_prompt_contains_examples_runtime_context_and_user_request(self):
        now = datetime(2026, 10, 27, 15, 30, tzinfo=ZoneInfo("Europe/Warsaw"))

        prompt = build_calendar_proposal_prompt(
            "Book lunch tomorrow at noon.",
            "Europe/Warsaw",
            now,
        )

        self.assertIn('"is_all_day":false', prompt)
        self.assertIn('"is_all_day":true', prompt)
        self.assertIn('"starts_at":null', prompt)
        self.assertIn("Current time: Tuesday, 2026-10-27T15:30:00+01:00", prompt)
        self.assertIn("Timezone: Europe/Warsaw", prompt)
        self.assertIn("today=2026-10-27", prompt)
        self.assertIn("tomorrow=2026-10-28", prompt)
        self.assertIn("day after tomorrow=2026-10-29", prompt)
        self.assertIn('"starts_at":"2026-04-08T14:00:00"', prompt)
        self.assertTrue(prompt.endswith("Book lunch tomorrow at noon."))
