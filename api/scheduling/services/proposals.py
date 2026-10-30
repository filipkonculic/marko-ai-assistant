from dataclasses import dataclass, field
from zoneinfo import ZoneInfo

from django.conf import settings
from django.utils import timezone

from accounts.models import User
from assistant.exceptions import LanguageModelResponseError
from assistant.llm.base import LanguageModelClient
from assistant.sources import AnswerSource
from chat.contracts import MessageExchange, MessageResult
from runtime_config.exceptions import FunctionalityNotConfiguredError
from runtime_config.models import ConfigurationRevision
from scheduling.models import CalendarEventProposal, NextcloudCalendarAccount
from scheduling.prompts import build_calendar_proposal_prompt
from scheduling.proposal_parsing import (
    CalendarProposalValues,
    parse_calendar_proposal_with_initial_values,
)


@dataclass(frozen=True)
class CalendarAnswerResult:
    proposal: CalendarProposalValues | None = None
    initial_values: dict = field(default_factory=dict)
    answer: str = ""
    sources: list[AnswerSource] = field(default_factory=list)
    fallback_reason: str = ""


class CalendarAssistantService:
    def __init__(
        self,
        revision: ConfigurationRevision,
        generator: LanguageModelClient,
    ):
        self.revision = revision
        self.generator = generator

    def answer(self, question: str, user: User) -> CalendarAnswerResult:
        if not NextcloudCalendarAccount.objects.filter(
            user=user,
            calendar_url__gt="",
        ).exists():
            raise FunctionalityNotConfiguredError(
                "Korisnički Nextcloud kalendar nije konfigurisan."
            )
        timezone_info = ZoneInfo(settings.CALENDAR_TIME_ZONE)
        prompt = build_calendar_proposal_prompt(
            question,
            settings.CALENDAR_TIME_ZONE,
            timezone.now().astimezone(timezone_info),
        )
        raw_output = self.generator.generate(prompt)
        proposal, initial_values = parse_calendar_proposal_with_initial_values(
            raw_output
        )
        return CalendarAnswerResult(
            proposal=proposal,
            initial_values=initial_values,
        )


def create_calendar_proposal(
    exchange: MessageExchange,
    result: MessageResult,
) -> None:
    if not isinstance(result, CalendarAnswerResult) or result.proposal is None:
        raise LanguageModelResponseError
    values = result.proposal
    CalendarEventProposal.objects.create(
        user=exchange.user_message.author,
        request_message=exchange.user_message,
        response_message=exchange.assistant_message,
        configuration_revision=exchange.assistant_message.configuration_revision,
        title=values.title,
        description=values.description,
        location=values.location,
        is_all_day=values.is_all_day,
        starts_at=values.starts_at,
        ends_at=values.ends_at,
        starts_on=values.starts_on,
        ends_on=values.ends_on,
        timezone=settings.CALENDAR_TIME_ZONE,
        initial_values=result.initial_values,
    )
