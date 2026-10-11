from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Exists, OuterRef, Subquery
from rest_framework import serializers

from knowledge.models import KnowledgeBaseIndex
from runtime_config.models import (
    ConfigurationProfile,
    ConfigurationRevision,
    Functionality,
)


def functionalities():
    drafts = ConfigurationRevision.objects.filter(
        configuration__functionality_id=OuterRef("pk"),
        status=ConfigurationRevision.Status.DRAFT,
    )
    indexes = KnowledgeBaseIndex.objects.filter(
        knowledge_base__functionality_id=OuterRef("pk")
    )
    return Functionality.objects.select_related(
        "active_configuration__current_revision",
        "knowledge_base__active_index",
    ).annotate(
        has_draft=Exists(drafts),
        rag_rebuild_processing=Exists(
            indexes.filter(status=KnowledgeBaseIndex.Status.PROCESSING)
        ),
        latest_rag_index_status=Subquery(
            indexes.order_by("-created_at", "-id").values("status")[:1]
        ),
    )


def profiles():
    return ConfigurationProfile.objects.select_related(
        "functionality",
        "current_revision",
    )


def revisions():
    return ConfigurationRevision.objects.select_related(
        "configuration__functionality__active_configuration__current_revision",
        "configuration__functionality__knowledge_base__active_index",
        "created_by",
        "activated_by",
        "llm_endpoint",
        "embedding_model",
        "reranker_model",
    )


def raise_api_validation(error: DjangoValidationError):
    if hasattr(error, "message_dict"):
        raise serializers.ValidationError(error.message_dict) from error
    raise serializers.ValidationError(error.messages) from error
