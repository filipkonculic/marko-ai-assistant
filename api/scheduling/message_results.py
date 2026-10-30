from chat.models import Message
from scheduling.models import CalendarEventProposal
from scheduling.serializers import (
    CalendarEventProposalAuditSerializer,
    CalendarEventProposalSerializer,
)


def serialize_calendar_proposal(
    message: Message,
    *,
    include_audit: bool = False,
) -> dict | None:
    try:
        proposal = message.calendar_event_proposal
    except CalendarEventProposal.DoesNotExist:
        return None
    serializer_class = (
        CalendarEventProposalAuditSerializer
        if include_audit
        else CalendarEventProposalSerializer
    )
    return serializer_class(proposal).data
