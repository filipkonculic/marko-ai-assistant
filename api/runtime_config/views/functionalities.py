from django.db.models import Exists, OuterRef, Subquery
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from knowledge.models import KnowledgeBaseIndex
from runtime_config.exceptions import FunctionalityBusyError
from runtime_config.models import ConfigurationRevision, Functionality
from runtime_config.serializers import FunctionalitySerializer
from runtime_config.services import deactivate_functionality


def _functionality_queryset():
    drafts = ConfigurationRevision.objects.filter(
        configuration__functionality_id=OuterRef("pk"),
        status=ConfigurationRevision.Status.DRAFT,
    )
    indexes = KnowledgeBaseIndex.objects.filter(
        knowledge_base__functionality_id=OuterRef("pk")
    )
    return (
        Functionality.objects.filter(is_active=True)
        .select_related(
            "active_configuration__current_revision__llm_endpoint",
            "knowledge_base__active_index",
        )
        .annotate(
            has_draft=Exists(drafts),
            rag_rebuild_processing=Exists(
                indexes.filter(status=KnowledgeBaseIndex.Status.PROCESSING)
            ),
            latest_rag_index_status=Subquery(
                indexes.order_by("-created_at", "-id").values("status")[:1]
            ),
        )
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def functionality_list(request):
    return Response(FunctionalitySerializer(_functionality_queryset(), many=True).data)


@api_view(["GET", "DELETE"])
@permission_classes([IsAdminUser])
def functionality_detail(request, functionality_code):
    functionality = get_object_or_404(
        _functionality_queryset(),
        code=functionality_code,
    )
    if request.method == "DELETE":
        try:
            deactivate_functionality(functionality)
        except FunctionalityBusyError as error:
            return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
        return Response(status=status.HTTP_204_NO_CONTENT)
    return Response(FunctionalitySerializer(functionality).data)
