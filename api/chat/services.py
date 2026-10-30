from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from accounts.models import User
from chat.contracts import (
    CompletionHook,
    MessageAssistant,
    MessageExchange,
    MessageResult,
    MessageRuntime,
)
from chat.exceptions import (
    ConversationAccessError,
    ConversationBusyError,
    MessageFeedbackError,
)
from chat.models import (
    Conversation,
    ConversationParticipant,
    Message,
    MessageFeedback,
    MessageSource,
)
from knowledge.models import DocumentChunk
from runtime_config.models import Functionality


def _validate_message_feedback_target(message: Message, user: User) -> None:
    if (
        not message.conversation.is_active
        or message.role != Message.Role.ASSISTANT
        or message.status != Message.Status.COMPLETED
    ):
        raise MessageFeedbackError(
            "Moguće je ocijeniti samo završen odgovor asistenta."
        )

    question_belongs_to_user = Message.objects.filter(
        conversation_id=message.conversation_id,
        sequence_number=message.sequence_number - 1,
        role=Message.Role.USER,
        author=user,
    ).exists()
    if not question_belongs_to_user:
        raise MessageFeedbackError("Možete ocijeniti samo odgovor na vlastito pitanje.")


@transaction.atomic
def set_message_feedback(
    message: Message,
    user: User,
    rating: str,
) -> MessageFeedback:
    _validate_message_feedback_target(message, user)
    feedback, _ = MessageFeedback.objects.update_or_create(
        message=message,
        user=user,
        defaults={"rating": rating},
    )
    return feedback


@transaction.atomic
def remove_message_feedback(message: Message, user: User) -> None:
    _validate_message_feedback_target(message, user)
    MessageFeedback.objects.filter(message=message, user=user).delete()


@transaction.atomic
def create_conversation(user: User) -> Conversation:
    conversation = Conversation.objects.create(created_by=user)
    ConversationParticipant.objects.create(
        conversation=conversation,
        user=user,
    )
    return conversation


def rename_conversation(conversation: Conversation, title: str) -> Conversation:
    conversation.title = title
    conversation.save(update_fields=["title", "updated_at"])
    return conversation


@transaction.atomic
def archive_conversation(conversation: Conversation, user: User) -> None:
    locked_conversation = Conversation.objects.select_for_update().get(
        pk=conversation.pk
    )
    if (
        not locked_conversation.is_active
        or not locked_conversation.participants.filter(user=user).exists()
    ):
        raise ConversationAccessError("Razgovor nije dostupan.")
    if locked_conversation.messages.filter(
        role=Message.Role.ASSISTANT,
        status=Message.Status.PENDING,
    ).exists():
        raise ConversationBusyError(
            "Razgovor nije moguće arhivirati dok se odgovor priprema."
        )
    locked_conversation.is_active = False
    locked_conversation.save(update_fields=["is_active", "updated_at"])


def _conversation_title(question: str) -> str:
    first_line = question.splitlines()[0].strip()
    if len(first_line) <= 80:
        return first_line
    return first_line[:79].rstrip() + "…"


def _error_code(error: Exception) -> str:
    return error.__class__.__name__[:100]


def _messages_with_sources(*message_ids: int) -> dict[int, Message]:
    return {
        message.id: message
        for message in Message.objects.filter(id__in=message_ids)
        .select_related("functionality")
        .prefetch_related(
            "sources__document_chunk__document_version__document",
            "calendar_event_proposal",
        )
    }


def _start_exchange(
    conversation: Conversation,
    user: User,
    content: str,
    functionality: Functionality,
    runtime: MessageRuntime,
) -> MessageExchange:
    with transaction.atomic():
        locked_conversation = Conversation.objects.select_for_update().get(
            pk=conversation.pk
        )
        is_participant = locked_conversation.participants.filter(
            user=user,
        ).exists()
        if not locked_conversation.is_active or not is_participant:
            raise ConversationAccessError("Potrebno je aktivno članstvo u razgovoru.")
        if locked_conversation.messages.filter(
            role=Message.Role.ASSISTANT,
            status=Message.Status.PENDING,
        ).exists():
            raise ConversationBusyError("Odgovor asistenta se već priprema.")

        last_sequence = (
            locked_conversation.messages.aggregate(maximum=Max("sequence_number"))[
                "maximum"
            ]
            or 0
        )
        now = timezone.now()
        user_message = Message.objects.create(
            conversation=locked_conversation,
            functionality=functionality,
            author=user,
            role=Message.Role.USER,
            content=content,
            sequence_number=last_sequence + 1,
            status=Message.Status.COMPLETED,
            completed_at=now,
        )
        assistant_message = Message.objects.create(
            conversation=locked_conversation,
            functionality=functionality,
            configuration_revision_id=runtime.configuration_revision_id,
            knowledge_base_index_id=runtime.knowledge_base_index_id,
            role=Message.Role.ASSISTANT,
            content="",
            sequence_number=last_sequence + 2,
            status=Message.Status.PENDING,
        )
        if not locked_conversation.title:
            locked_conversation.title = _conversation_title(content)
        locked_conversation.save(update_fields=["title", "updated_at"])

    return MessageExchange(
        user_message=user_message,
        assistant_message=assistant_message,
    )


def _complete_exchange(
    conversation_id: int,
    exchange: MessageExchange,
    result: MessageResult,
    completion_hook: CompletionHook | None = None,
) -> MessageExchange:
    with transaction.atomic():
        assistant_message = exchange.assistant_message
        assistant_message.content = result.answer
        assistant_message.status = Message.Status.COMPLETED
        assistant_message.completed_at = timezone.now()
        assistant_message.fallback_reason = result.fallback_reason
        assistant_message.save(
            update_fields=[
                "content",
                "status",
                "completed_at",
                "fallback_reason",
            ]
        )

        chunks = DocumentChunk.objects.in_bulk(
            source.chunk_id for source in result.sources
        )
        if len(chunks) != len(result.sources):
            raise RuntimeError("Izvor odgovora više ne postoji.")
        MessageSource.objects.bulk_create(
            [
                MessageSource(
                    message=assistant_message,
                    document_chunk=chunks[source.chunk_id],
                    position=position,
                    embedding_score=source.embedding_score,
                    rerank_score=source.rerank_score,
                    selection_status=source.selection_status,
                )
                for position, source in enumerate(result.sources)
            ]
        )
        if completion_hook is not None:
            completion_hook(exchange, result)
        Conversation.objects.filter(pk=conversation_id).update(
            updated_at=timezone.now()
        )

    messages = _messages_with_sources(
        exchange.user_message.pk,
        exchange.assistant_message.pk,
    )
    return MessageExchange(
        user_message=messages[exchange.user_message.pk],
        assistant_message=messages[exchange.assistant_message.pk],
    )


def _fail_exchange(
    conversation_id: int,
    assistant_message: Message,
    error: Exception,
) -> None:
    Message.objects.filter(pk=assistant_message.pk).update(
        status=Message.Status.FAILED,
        error_code=_error_code(error),
        completed_at=timezone.now(),
    )
    Conversation.objects.filter(pk=conversation_id).update(updated_at=timezone.now())


def send_message(
    conversation: Conversation,
    user: User,
    content: str,
    functionality: Functionality,
    runtime: MessageRuntime,
    assistant: MessageAssistant,
    completion_hook: CompletionHook | None = None,
) -> MessageExchange:
    exchange = _start_exchange(conversation, user, content, functionality, runtime)

    try:
        result = assistant.answer(content, user)
        return _complete_exchange(
            conversation.pk,
            exchange,
            result,
            completion_hook,
        )
    except Exception as error:
        _fail_exchange(conversation.pk, exchange.assistant_message, error)
        raise
