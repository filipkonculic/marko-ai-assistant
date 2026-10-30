from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from accounts.models import User
from assistant.sources import AnswerSource
from chat.models import Message


@dataclass(frozen=True)
class MessageRuntime:
    configuration_revision_id: int
    knowledge_base_index_id: int | None = None


class MessageResult(Protocol):
    answer: str
    sources: list[AnswerSource]
    fallback_reason: str


class MessageAssistant(Protocol):
    def answer(self, question: str, user: User) -> MessageResult: ...


@dataclass(frozen=True)
class MessageExchange:
    user_message: Message
    assistant_message: Message


CompletionHook = Callable[[MessageExchange, MessageResult], None]
