from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from scheduling.exceptions import (
    CalendarAccountConfigurationError,
    CalendarProposalStateError,
    CalendarProposalValidationError,
    NextcloudUnavailableError,
)
from scheduling.models import CalendarEventProposal, NextcloudCalendarAccount
from scheduling.serializers import (
    CalendarEventProposalSerializer,
    CalendarEventProposalUpdateSerializer,
    NextcloudCalendarAccountCheckSerializer,
    NextcloudCalendarAccountSerializer,
)
from scheduling.services import (
    cancel_calendar_proposal,
    check_calendar_account,
    confirm_calendar_proposal,
    save_calendar_account,
    update_calendar_proposal,
)


@api_view(["GET", "PUT"])
@permission_classes([IsAdminUser])
def admin_user_calendar_account(request, user_id):
    user_filters = {"pk": user_id}
    if request.method != "GET":
        user_filters["is_active"] = True
    user = get_object_or_404(get_user_model(), **user_filters)
    account = NextcloudCalendarAccount.objects.filter(user=user).first()
    if request.method == "GET":
        if account is None:
            return JsonResponse(None, safe=False)
        return Response(NextcloudCalendarAccountSerializer(account).data)
    serializer = NextcloudCalendarAccountSerializer(
        account,
        data=request.data,
        partial=account is not None,
    )
    serializer.is_valid(raise_exception=True)
    account = save_calendar_account(user, serializer.validated_data)
    return Response(
        NextcloudCalendarAccountSerializer(account).data,
        status=status.HTTP_200_OK if serializer.instance else status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_user_calendar_account_check(request, user_id):
    get_object_or_404(get_user_model(), pk=user_id, is_active=True)
    account = NextcloudCalendarAccount.objects.filter(user_id=user_id).first()
    serializer = NextcloudCalendarAccountCheckSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        calendars = check_calendar_account(account, **serializer.validated_data)
    except CalendarAccountConfigurationError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    except NextcloudUnavailableError as error:
        return Response(
            {"detail": str(error)},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response(
        {
            "calendars": [
                {"url": calendar.url, "display_name": calendar.display_name}
                for calendar in calendars
            ],
        }
    )


def _user_proposal(user, proposal_id):
    return get_object_or_404(
        CalendarEventProposal,
        pk=proposal_id,
        user=user,
    )


@api_view(["PATCH"])
def calendar_proposal_detail(request, proposal_id):
    proposal = _user_proposal(request.user, proposal_id)
    serializer = CalendarEventProposalUpdateSerializer(
        proposal,
        data=request.data,
        partial=True,
    )
    serializer.is_valid(raise_exception=True)
    try:
        proposal = update_calendar_proposal(proposal, serializer.validated_data)
    except CalendarProposalStateError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    return Response(CalendarEventProposalSerializer(proposal).data)


@api_view(["POST"])
def calendar_proposal_confirm(request, proposal_id):
    proposal = _user_proposal(request.user, proposal_id)
    try:
        proposal = confirm_calendar_proposal(proposal)
    except CalendarProposalValidationError as error:
        return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
    except (CalendarProposalStateError, CalendarAccountConfigurationError) as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    except NextcloudUnavailableError as error:
        return Response(
            {"detail": str(error)},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response(CalendarEventProposalSerializer(proposal).data)


@api_view(["POST"])
def calendar_proposal_cancel(request, proposal_id):
    proposal = _user_proposal(request.user, proposal_id)
    try:
        proposal = cancel_calendar_proposal(proposal)
    except CalendarProposalStateError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    return Response(CalendarEventProposalSerializer(proposal).data)
