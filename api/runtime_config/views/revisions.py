from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from runtime_config.exceptions import (
    ConfigurationRevisionError,
    RevisionActivationFailedError,
)
from runtime_config.models import ConfigurationRevision
from runtime_config.serializers import (
    ConfigurationRevisionSerializer,
    ConfigurationRevisionWriteSerializer,
    RevisionListQuerySerializer,
)
from runtime_config.services import (
    calculate_revision_impact,
    update_draft_revision,
    validate_revision,
)
from runtime_config.services.activation import (
    activate_revision,
    recover_interrupted_activation,
)
from runtime_config.views.errors import raise_api_validation


def _revision_records():
    return ConfigurationRevision.objects.select_related(
        "configuration__functionality__active_configuration__current_revision",
        "configuration__functionality__knowledge_base__active_index",
        "created_by",
        "activated_by",
        "llm_endpoint",
        "knowledge_settings__embedding_model",
        "knowledge_settings__reranker_model",
    )


def _active_revision_queryset():
    return _revision_records().filter(
        configuration__functionality__is_active=True,
        configuration__is_active=True,
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def revision_list(request):
    query = RevisionListQuerySerializer(data=request.query_params)
    query.is_valid(raise_exception=True)
    result = _revision_records().filter(
        configuration_id=query.validated_data["profile_id"]
    )
    return Response(ConfigurationRevisionSerializer(result, many=True).data)


@api_view(["GET", "PATCH"])
@permission_classes([IsAdminUser])
def revision_detail(request, revision_id):
    if request.method == "GET":
        revision = get_object_or_404(_revision_records(), pk=revision_id)
        return Response(ConfigurationRevisionSerializer(revision).data)
    revision = get_object_or_404(_active_revision_queryset(), pk=revision_id)

    serializer = ConfigurationRevisionWriteSerializer(
        revision,
        data=request.data,
        partial=True,
    )
    serializer.is_valid(raise_exception=True)
    try:
        revision = update_draft_revision(revision, serializer.validated_data)
    except DjangoValidationError as error:
        raise_api_validation(error)
    except ConfigurationRevisionError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    return Response(ConfigurationRevisionSerializer(revision).data)


@api_view(["POST"])
@permission_classes([IsAdminUser])
def revision_validate(request, revision_id):
    revision = get_object_or_404(_active_revision_queryset(), pk=revision_id)
    try:
        validate_revision(revision)
    except DjangoValidationError as error:
        return Response({"valid": False, "errors": error.message_dict})
    return Response({"valid": True, "errors": {}})


@api_view(["GET"])
@permission_classes([IsAdminUser])
def revision_impact(request, revision_id):
    revision = get_object_or_404(_active_revision_queryset(), pk=revision_id)
    return Response(calculate_revision_impact(revision).as_dict())


@api_view(["POST"])
@permission_classes([IsAdminUser])
def revision_activate(request, revision_id):
    get_object_or_404(_active_revision_queryset(), pk=revision_id)
    try:
        result = activate_revision(revision_id, request.user)
    except DjangoValidationError as error:
        raise_api_validation(error)
    except RevisionActivationFailedError as error:
        return Response(
            {"detail": str(error)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    except ConfigurationRevisionError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    return Response(
        {
            "revision_id": result.revision_id,
            "functionality_code": result.functionality_code,
            "reindexed": result.reindexed,
            "active_index_id": result.active_index_id,
        }
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def revision_activation_status(request, revision_id):
    revision = get_object_or_404(_active_revision_queryset(), pk=revision_id)
    functionality = revision.configuration.functionality
    knowledge_base = getattr(functionality, "knowledge_base", None)
    candidate = revision.knowledge_base_indexes.order_by("-created_at").first()
    active_revision_id = (
        functionality.active_configuration.current_revision_id
        if functionality.active_configuration_id
        else None
    )
    return Response(
        {
            "revision_id": revision.pk,
            "status": revision.status,
            "is_active": active_revision_id == revision.pk,
            "activated_by_username": (
                revision.activated_by.username if revision.activated_by else None
            ),
            "activated_at": revision.activated_at,
            "activation_error": revision.activation_error,
            "active_revision_id": active_revision_id,
            "active_index_id": (
                knowledge_base.active_index_id if knowledge_base else None
            ),
            "previous_runtime_available": bool(
                active_revision_id
                and active_revision_id != revision.pk
                and knowledge_base
                and knowledge_base.active_index_id
            ),
            "candidate_index": (
                {
                    "id": candidate.pk,
                    "status": candidate.status,
                    "created_at": candidate.created_at,
                    "completed_at": candidate.completed_at,
                    "error": candidate.error_message,
                }
                if candidate
                else None
            ),
        }
    )


@api_view(["POST"])
@permission_classes([IsAdminUser])
def revision_activation_recover(request, revision_id):
    get_object_or_404(_active_revision_queryset(), pk=revision_id)
    try:
        recover_interrupted_activation(revision_id)
    except ConfigurationRevisionError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    return Response(
        {
            "revision_id": revision_id,
            "status": "failed",
            "detail": "Prekinuta aktivacija je oporavljena.",
        }
    )
