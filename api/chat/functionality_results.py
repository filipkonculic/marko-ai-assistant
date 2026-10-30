from chat.functionality_registry import get_result_serializer
from chat.models import Message


def serialize_message_result(
    message: Message,
    *,
    include_audit: bool = False,
) -> dict | None:
    serializer = get_result_serializer(message.functionality.code)
    return serializer(message, include_audit=include_audit) if serializer else None
