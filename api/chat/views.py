import logging

from django.db.models import Exists, OuterRef, Prefetch, Subquery, Value
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from assistant.exceptions import (
    LanguageModelResponseError,
    LanguageModelTimeoutError,
    LanguageModelUnavailableError,
)
from chat.exceptions import (
    ConversationAccessError,
    ConversationBusyError,
    MessageFeedbackError,
)
from chat.execution import build_message_execution
from chat.models import (
    Conversation,
    ConversationParticipant,
    Message,
    MessageFeedback,
    MessageSource,
)
from chat.serializers import (
    ChatFunctionalitySerializer,
    ConversationDetailSerializer,
    ConversationSerializer,
    ConversationTitleSerializer,
    FeedbackDetailSerializer,
    FeedbackListSerializer,
    MessageCreateSerializer,
    MessageFeedbackSerializer,
    MessageSerializer,
)
from chat.services import (
    archive_conversation,
    create_conversation,
    remove_message_feedback,
    rename_conversation,
    send_message,
    set_message_feedback,
)
from runtime_config.exceptions import RuntimeConfigurationError
from runtime_config.models import Functionality

logger = logging.getLogger(__name__)


def _feedback_queryset():
    question = Message.objects.filter(
        conversation_id=OuterRef("message__conversation_id"),
        sequence_number=OuterRef("message__sequence_number") - Value(1),
        role=Message.Role.USER,
    )
    return (
        MessageFeedback.objects.select_related(
            "user",
            "message__functionality",
        )
        .annotate(
            question_content=Subquery(question.values("content")[:1]),
        )
        .order_by("-updated_at", "-id")
    )


def _feedback_detail_queryset():
    sources = MessageSource.objects.select_related(
        "document_chunk__document_version__document",
    )
    return (
        _feedback_queryset()
        .select_related(
            "message__conversation",
            "message__configuration_revision__configuration__functionality",
            "message__knowledge_base_index",
        )
        .prefetch_related(
            Prefetch("message__sources", queryset=sources),
        )
    )


def _accessible_conversations(user):
    return Conversation.objects.filter(
        participants__user=user,
        is_active=True,
    ).distinct()


def _conversation_records_with_messages(user):
    participation = ConversationParticipant.objects.filter(
        conversation_id=OuterRef("pk"),
        conversation__is_active=True,
        user=user,
    )
    messages = Message.objects.select_related("functionality").prefetch_related(
        "sources__document_chunk__document_version__document",
        "calendar_event_proposal",
        Prefetch(
            "feedback_entries",
            queryset=MessageFeedback.objects.filter(user=user),
            to_attr="current_user_feedback",
        ),
    )
    return Conversation.objects.annotate(
        can_interact=Exists(participation)
    ).prefetch_related(
        Prefetch("messages", queryset=messages),
    )


def _conversations_with_messages(user):
    return (
        _conversation_records_with_messages(user)
        .filter(
            participants__user=user,
            is_active=True,
        )
        .distinct()
    )


@api_view(["GET"])
def functionality_list(request):
    functionalities = Functionality.objects.filter(is_active=True)
    return Response(ChatFunctionalitySerializer(functionalities, many=True).data)


@api_view(["GET"])
@permission_classes([IsAdminUser])
def feedback_list(request):
    feedback = _feedback_queryset()
    return Response(FeedbackListSerializer(feedback, many=True).data)


@api_view(["GET"])
@permission_classes([IsAdminUser])
def feedback_detail(request, feedback_id):
    feedback = get_object_or_404(_feedback_detail_queryset(), pk=feedback_id)
    return Response(FeedbackDetailSerializer(feedback).data)


@api_view(["GET", "POST"])
def conversation_list(request):
    if request.method == "GET":
        conversations = _accessible_conversations(request.user)
        return Response(ConversationSerializer(conversations, many=True).data)

    conversation = create_conversation(request.user)
    conversation = _conversation_records_with_messages(request.user).get(
        pk=conversation.pk,
    )
    return Response(
        ConversationDetailSerializer(conversation).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["PUT", "DELETE"])
def message_feedback_detail(request, message_id):
    message = get_object_or_404(
        Message.objects.filter(
            pk=message_id,
            conversation__participants__user=request.user,
            conversation__is_active=True,
        ).distinct(),
    )
    try:
        if request.method == "DELETE":
            remove_message_feedback(message, request.user)
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = MessageFeedbackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        feedback = set_message_feedback(
            message,
            request.user,
            serializer.validated_data["rating"],
        )
    except MessageFeedbackError as error:
        return Response(
            {"detail": str(error)},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return Response(MessageFeedbackSerializer(feedback).data)


@api_view(["GET", "PATCH", "DELETE"])
def conversation_detail(request, conversation_id):
    conversations = _conversations_with_messages(request.user)
    if request.method == "GET" and request.user.is_staff:
        conversations = _conversation_records_with_messages(request.user)
    conversation = get_object_or_404(
        conversations,
        pk=conversation_id,
    )
    if request.method == "DELETE":
        try:
            archive_conversation(conversation, request.user)
        except ConversationAccessError:
            return Response(status=status.HTTP_404_NOT_FOUND)
        except ConversationBusyError as error:
            return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
        return Response(status=status.HTTP_204_NO_CONTENT)
    if request.method == "PATCH":
        serializer = ConversationTitleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rename_conversation(conversation, serializer.validated_data["title"])
        return Response(ConversationSerializer(conversation).data)
    return Response(ConversationDetailSerializer(conversation).data)


@api_view(["POST"])
def conversation_message_list(request, conversation_id):
    serializer = MessageCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    functionality_code = serializer.validated_data["functionality_code"]
    conversation = get_object_or_404(
        _accessible_conversations(request.user),
        pk=conversation_id,
    )

    try:
        functionality = Functionality.objects.get(
            code=functionality_code,
            is_active=True,
        )
        execution = build_message_execution(functionality)
        exchange = send_message(
            conversation,
            request.user,
            serializer.validated_data["content"],
            functionality,
            execution.runtime,
            execution.assistant,
            execution.completion_hook,
        )
    except Functionality.DoesNotExist:
        return Response(
            {"detail": f"Funkcionalnost {functionality_code!r} nije konfigurirana."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    except ConversationAccessError:
        return Response(status=status.HTTP_404_NOT_FOUND)
    except ConversationBusyError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    except LanguageModelUnavailableError:
        return Response(
            {"detail": "Jezički model trenutno nije dostupan."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    except LanguageModelTimeoutError:
        return Response(
            {"detail": "Isteklo je vrijeme čekanja na odgovor jezičkog modela."},
            status=status.HTTP_504_GATEWAY_TIMEOUT,
        )
    except LanguageModelResponseError:
        logger.exception("The language model returned an invalid response")
        return Response(
            {"detail": "Jezički model je vratio neispravan odgovor."},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    except RuntimeConfigurationError as error:
        return Response(
            {"detail": str(error)},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response(
        {
            "user_message": MessageSerializer(exchange.user_message).data,
            "assistant_message": MessageSerializer(exchange.assistant_message).data,
        },
        status=status.HTTP_201_CREATED,
    )
