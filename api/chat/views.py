import logging

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from assistant.exceptions import (
    LanguageModelResponseError,
    LanguageModelTimeoutError,
    LanguageModelUnavailableError,
)
from assistant.services import get_assistant_service
from chat.exceptions import ConversationAccessError, ConversationBusyError
from chat.models import Conversation, ConversationParticipant
from chat.serializers import (
    ConversationDetailSerializer,
    ConversationSerializer,
    MessageCreateSerializer,
    MessageSerializer,
)
from chat.services import create_conversation, send_message


logger = logging.getLogger(__name__)


def _accessible_conversations(user):
    return Conversation.objects.filter(
        participants__user=user,
        participants__status=ConversationParticipant.Status.ACTIVE,
        archived_at__isnull=True,
    ).distinct()


def _conversation_with_messages(user, conversation_id):
    return get_object_or_404(
        _accessible_conversations(user).prefetch_related(
            "messages__sources__document_chunk__document_version__document"
        ),
        pk=conversation_id,
    )


@api_view(["GET", "POST"])
def conversation_list(request):
    if request.method == "GET":
        conversations = _accessible_conversations(request.user)
        return Response(ConversationSerializer(conversations, many=True).data)

    conversation = create_conversation(request.user)
    return Response(
        ConversationDetailSerializer(conversation).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
def conversation_detail(request, conversation_id):
    conversation = _conversation_with_messages(request.user, conversation_id)
    return Response(ConversationDetailSerializer(conversation).data)


@api_view(["POST"])
def conversation_message_list(request, conversation_id):
    serializer = MessageCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    conversation = get_object_or_404(
        _accessible_conversations(request.user),
        pk=conversation_id,
    )

    try:
        exchange = send_message(
            conversation,
            request.user,
            serializer.validated_data["content"],
            get_assistant_service(),
        )
    except ConversationAccessError:
        return Response(status=status.HTTP_404_NOT_FOUND)
    except ConversationBusyError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    except LanguageModelUnavailableError:
        return Response(
            {"detail": "The local language model is not available."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    except LanguageModelTimeoutError:
        return Response(
            {"detail": "The local language model timed out."},
            status=status.HTTP_504_GATEWAY_TIMEOUT,
        )
    except LanguageModelResponseError:
        logger.exception("The language model returned an invalid response")
        return Response(
            {"detail": "The local language model returned an invalid response."},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    except Exception:
        logger.exception("Unexpected chat message failure")
        return Response(
            {"detail": "The assistant could not process the message."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response(
        {
            "user_message": MessageSerializer(exchange.user_message).data,
            "assistant_message": MessageSerializer(exchange.assistant_message).data,
        },
        status=status.HTTP_201_CREATED,
    )
