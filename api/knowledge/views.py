from django.conf import settings
from django.contrib.auth.models import Group
from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from config.assistant_configuration import AssistantConfiguration
from knowledge.exceptions import (
    DuplicateDocumentVersionError,
    InvalidDocumentVersionStatusError,
    UnsupportedDocumentFormatError,
)
from knowledge.models import Document, DocumentVersion
from knowledge.serializers import (
    DocumentSerializer,
    DocumentVersionSerializer,
    DocumentVersionUploadSerializer,
    GroupSerializer,
)
from knowledge.services import create_document_version, ingest_document_version
from vector.factory import create_vector_store


def _document_versions():
    return DocumentVersion.objects.annotate(chunk_count=Count("chunks"))


@api_view(["GET"])
@permission_classes([IsAdminUser])
def group_list(request):
    groups = Group.objects.order_by("name")
    return Response(GroupSerializer(groups, many=True).data)


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def document_list(request):
    if request.method == "GET":
        documents = Document.objects.prefetch_related("allowed_groups")
        return Response(DocumentSerializer(documents, many=True).data)

    serializer = DocumentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    document = serializer.save(created_by=request.user)
    return Response(
        DocumentSerializer(document).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PUT", "PATCH"])
@permission_classes([IsAdminUser])
def document_detail(request, document_id):
    document = get_object_or_404(
        Document.objects.prefetch_related("allowed_groups"),
        pk=document_id,
    )
    if request.method == "GET":
        return Response(DocumentSerializer(document).data)

    serializer = DocumentSerializer(
        document,
        data=request.data,
        partial=request.method == "PATCH",
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
@parser_classes([MultiPartParser, FormParser])
def document_version_list(request, document_id):
    document = get_object_or_404(Document, pk=document_id)
    if request.method == "GET":
        versions = _document_versions().filter(document=document)
        return Response(DocumentVersionSerializer(versions, many=True).data)

    serializer = DocumentVersionUploadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        version = create_document_version(
            document,
            serializer.validated_data["file"],
            request.user,
        )
    except UnsupportedDocumentFormatError as error:
        return Response({"file": [str(error)]}, status=status.HTTP_400_BAD_REQUEST)
    except DuplicateDocumentVersionError as error:
        return Response({"file": [str(error)]}, status=status.HTTP_409_CONFLICT)

    version = _document_versions().get(pk=version.pk)
    return Response(
        DocumentVersionSerializer(version).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([IsAdminUser])
def ingest_document_version_view(request, version_id):
    version = get_object_or_404(DocumentVersion, pk=version_id)
    configuration = AssistantConfiguration.from_environment(settings.BASE_DIR)
    vector_store = create_vector_store(configuration.retrieval_index)
    try:
        result = ingest_document_version(configuration, vector_store, version)
    except InvalidDocumentVersionStatusError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)

    version = _document_versions().get(pk=version.pk)
    return Response(
        {
            "version": DocumentVersionSerializer(version).data,
            "processed_chunk_count": result.chunk_count,
        }
    )
