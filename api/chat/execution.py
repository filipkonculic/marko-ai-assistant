from dataclasses import dataclass

from assistant.services import get_assistant_service
from chat.contracts import CompletionHook, MessageAssistant, MessageRuntime
from chat.functionality_registry import get_execution_builder
from runtime_config.exceptions import FunctionalityNotConfiguredError
from runtime_config.models import Functionality
from runtime_config.services import get_functionality_runtime


@dataclass(frozen=True)
class MessageExecution:
    runtime: MessageRuntime
    assistant: MessageAssistant
    completion_hook: CompletionHook | None = None


def build_message_execution(functionality: Functionality) -> MessageExecution:
    if functionality.uses_knowledge_base:
        runtime = get_functionality_runtime(functionality.code)
        return MessageExecution(
            MessageRuntime(
                configuration_revision_id=runtime.configuration_revision_id,
                knowledge_base_index_id=runtime.knowledge_base_index_id,
            ),
            get_assistant_service(runtime),
        )
    builder = get_execution_builder(functionality.code)
    if builder is None:
        raise FunctionalityNotConfiguredError(
            f"Funkcionalnost {functionality.code!r} nema runtime implementaciju."
        )
    execution = builder(functionality)
    return MessageExecution(
        execution.runtime,
        execution.assistant,
        execution.completion_hook,
    )
