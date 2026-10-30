from collections.abc import Callable
from typing import Protocol

from chat.contracts import CompletionHook, MessageAssistant, MessageRuntime
from chat.models import Message
from runtime_config.models import Functionality


class FunctionalityExecution(Protocol):
    runtime: MessageRuntime
    assistant: MessageAssistant
    completion_hook: CompletionHook | None


ExecutionBuilder = Callable[[Functionality], FunctionalityExecution]


class MessageResultSerializer(Protocol):
    def __call__(
        self,
        message: Message,
        *,
        include_audit: bool = False,
    ) -> dict | None: ...


_execution_builders: dict[str, ExecutionBuilder] = {}
_result_serializers: dict[str, MessageResultSerializer] = {}


def register_functionality(
    code: str,
    *,
    execution_builder: ExecutionBuilder,
    result_serializer: MessageResultSerializer,
) -> None:
    existing_builder = _execution_builders.get(code)
    existing_serializer = _result_serializers.get(code)
    if existing_builder is not None or existing_serializer is not None:
        if (
            existing_builder is execution_builder
            and existing_serializer is result_serializer
        ):
            return
        raise RuntimeError(f"Functionality {code!r} is already registered.")
    _execution_builders[code] = execution_builder
    _result_serializers[code] = result_serializer


def get_execution_builder(code: str) -> ExecutionBuilder | None:
    return _execution_builders.get(code)


def get_result_serializer(code: str) -> MessageResultSerializer | None:
    return _result_serializers.get(code)
