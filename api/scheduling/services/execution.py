from dataclasses import dataclass

from assistant.services import create_language_model_client
from chat.contracts import CompletionHook, MessageRuntime
from runtime_config.models import Functionality
from runtime_config.services import get_active_configuration_revision
from scheduling.services.proposals import (
    CalendarAssistantService,
    create_calendar_proposal,
)


@dataclass(frozen=True)
class CalendarExecution:
    runtime: MessageRuntime
    assistant: CalendarAssistantService
    completion_hook: CompletionHook


def build_calendar_execution(functionality: Functionality) -> CalendarExecution:
    revision = get_active_configuration_revision(functionality)
    return CalendarExecution(
        runtime=MessageRuntime(configuration_revision_id=revision.pk),
        assistant=CalendarAssistantService(
            revision,
            create_language_model_client(revision),
        ),
        completion_hook=create_calendar_proposal,
    )
