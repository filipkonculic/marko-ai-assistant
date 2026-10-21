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
from chat.models import Conversation
from chat.serializers import (
    ChatFunctionalitySerializer,
    ConversationDetailSerializer,
    ConversationSerializer,
    ConversationTitleSerializer,
    MessageCreateSerializer,
    MessageSerializer,
)
from chat.services import create_conversation, rename_conversation, send_message
from runtime_config.exceptions import RuntimeConfigurationError
from runtime_config.models import Functionality

logger = logging.getLogger(__name__)


@api_view(["GET"])
def functionality_list(request):
    functionalities = Functionality.objects.filter(is_active=True)
    return Response(ChatFunctionalitySerializer(functionalities, many=True).data)


def _accessible_conversations(user):
    return Conversation.objects.filter(
        participants__user=user,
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


@api_view(["GET", "PATCH"])
def conversation_detail(request, conversation_id):
    conversation = _conversation_with_messages(request.user, conversation_id)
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
        exchange = send_message(
            conversation,
            request.user,
            serializer.validated_data["content"],
            functionality,
            get_assistant_service(functionality_code),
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
