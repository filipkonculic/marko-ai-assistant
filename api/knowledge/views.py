from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from knowledge.exceptions import (
    DocumentHasNoActiveVersionError,
    DocumentInUseError,
    DocumentVersionAlreadyCurrentError,
    DuplicateDocumentVersionError,
    KnowledgeBaseBusyError,
    KnowledgeBaseNotConfiguredError,
    KnowledgeBaseRebuildError,
    UnsupportedDocumentFormatError,
)
from knowledge.models import Document, DocumentVersion, KnowledgeBaseDocument
from knowledge.serializers import (
    DocumentMembershipBulkSerializer,
    DocumentMembershipSerializer,
    DocumentSerializer,
    DocumentVersionSerializer,
    DocumentVersionUploadSerializer,
)
from knowledge.services import (
    activate_document_version,
    add_documents_to_functionality,
    archive_document,
    create_document,
    create_document_version,
    remove_documents_from_functionality,
    update_document,
)
from runtime_config.exceptions import RuntimeConfigurationError
from runtime_config.serializers import FunctionalityContextSerializer


def _document_versions():
    return DocumentVersion.objects.filter(document__is_active=True)


def _document_memberships():
    return KnowledgeBaseDocument.objects.select_related(
        "knowledge_base__functionality",
        "document",
        "added_by",
    ).prefetch_related("document__allowed_groups", "document__versions")


def _membership_error_response(error):
    if isinstance(error, KnowledgeBaseRebuildError):
        response_status = status.HTTP_500_INTERNAL_SERVER_ERROR
    elif isinstance(
        error,
        (KnowledgeBaseNotConfiguredError, RuntimeConfigurationError),
    ):
        response_status = status.HTTP_503_SERVICE_UNAVAILABLE
    else:
        response_status = status.HTTP_409_CONFLICT
    return Response({"detail": str(error)}, status=response_status)


@api_view(["GET", "POST", "DELETE"])
@permission_classes([IsAdminUser])
def document_membership_list(request):
    if request.method == "GET":
        context = FunctionalityContextSerializer(data=request.query_params)
        context.is_valid(raise_exception=True)
        memberships = _document_memberships().filter(
            knowledge_base__functionality__is_active=True,
            knowledge_base__functionality__code=(
                context.validated_data["functionality_code"]
            ),
        )
        return Response(DocumentMembershipSerializer(memberships, many=True).data)

    serializer = DocumentMembershipBulkSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    if request.method == "DELETE":
        try:
            remove_documents_from_functionality(
                serializer.validated_data["documents"],
                serializer.validated_data["functionality_code"],
            )
        except (
            KnowledgeBaseBusyError,
            KnowledgeBaseNotConfiguredError,
            KnowledgeBaseRebuildError,
            RuntimeConfigurationError,
        ) as error:
            return _membership_error_response(error)
        return Response(status=status.HTTP_204_NO_CONTENT)

    try:
        result = add_documents_to_functionality(
            serializer.validated_data["documents"],
            serializer.validated_data["functionality_code"],
            request.user,
        )
    except (
        DocumentHasNoActiveVersionError,
        KnowledgeBaseBusyError,
        KnowledgeBaseNotConfiguredError,
        KnowledgeBaseRebuildError,
        RuntimeConfigurationError,
    ) as error:
        return _membership_error_response(error)

    links = _document_memberships().filter(pk__in=[link.pk for link in result.links])
    return Response(
        {
            "memberships": DocumentMembershipSerializer(links, many=True).data,
            "created_count": result.created_count,
            "existing_count": result.existing_count,
        },
        status=status.HTTP_201_CREATED if result.created_count else status.HTTP_200_OK,
    )


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def document_list(request):
    if request.method == "GET":
        documents = Document.objects.filter(is_active=True).prefetch_related(
            "allowed_groups", "versions"
        )
        return Response(DocumentSerializer(documents, many=True).data)

    serializer = DocumentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    document = create_document(serializer.validated_data, request.user)
    return Response(
        DocumentSerializer(document).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAdminUser])
def document_detail(request, document_id):
    document = get_object_or_404(
        Document.objects.filter(is_active=True).prefetch_related(
            "allowed_groups", "versions"
        ),
        pk=document_id,
    )
    if request.method == "GET":
        return Response(DocumentSerializer(document).data)
    if request.method == "DELETE":
        try:
            archive_document(document)
        except DocumentInUseError as error:
            return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = DocumentSerializer(
        document,
        data=request.data,
        partial=request.method == "PATCH",
    )
    serializer.is_valid(raise_exception=True)
    try:
        document = update_document(document, serializer.validated_data)
    except KnowledgeBaseBusyError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    return Response(DocumentSerializer(document).data)


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
@parser_classes([MultiPartParser, FormParser])
def document_version_list(request, document_id):
    document = get_object_or_404(Document, pk=document_id, is_active=True)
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
def activate_document_version_view(
    request,
    version_id,
):
    version = get_object_or_404(_document_versions(), pk=version_id)
    try:
        result = activate_document_version(version)
    except DocumentVersionAlreadyCurrentError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    except KnowledgeBaseBusyError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    except RuntimeConfigurationError as error:
        return Response(
            {"detail": str(error)},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    except KnowledgeBaseRebuildError as error:
        return Response(
            {"detail": str(error)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    version = _document_versions().get(pk=version.pk)
    return Response(
        {
            "version": DocumentVersionSerializer(version).data,
            "processed_chunk_count": result.chunk_count,
            "rebuilt_knowledge_base_count": result.knowledge_base_count,
        }
    )
