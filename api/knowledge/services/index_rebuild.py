from dataclasses import dataclass
from datetime import datetime
from typing import Iterable
from uuid import uuid4

from django.utils import timezone

from knowledge.models import DocumentVersion, KnowledgeBase, KnowledgeBaseIndex
from knowledge.services.indexing import EmbeddingModel, create_embedding_model
from knowledge.services.ingestion import (
    CandidateIndexBuildResult,
    build_candidate_index,
)
from runtime_config.models import ConfigurationRevision
from runtime_config.services import build_assistant_configuration
from vector.configuration import VectorStoreConfiguration, create_storage_identifier
from vector.factory import create_vector_store


@dataclass(frozen=True)
class CandidateIndexReservation:
    knowledge_base_id: int
    index_id: int
    revision_id: int
    previous_index_id: int | None


def reserve_candidate_index(
    knowledge_base: KnowledgeBase,
    revision: ConfigurationRevision,
) -> CandidateIndexReservation:
    candidate = KnowledgeBaseIndex.objects.create(
        knowledge_base=knowledge_base,
        configuration_revision=revision,
        storage_identifier=create_storage_identifier(
            revision.vector_store_implementation,
            f"kb-{knowledge_base.pk}-revision-{revision.pk}-{uuid4().hex}",
        ),
        status=KnowledgeBaseIndex.Status.PROCESSING,
        started_at=timezone.now(),
    )
    return CandidateIndexReservation(
        knowledge_base_id=knowledge_base.pk,
        index_id=candidate.pk,
        revision_id=revision.pk,
        previous_index_id=knowledge_base.active_index_id,
    )


def build_reserved_candidate(
    reservation: CandidateIndexReservation,
    versions: Iterable[DocumentVersion],
    target_version: DocumentVersion | None,
    embedding_models: dict[str, EmbeddingModel] | None = None,
) -> CandidateIndexBuildResult:
    candidate = KnowledgeBaseIndex.objects.select_related(
        "configuration_revision__embedding_model",
        "configuration_revision__reranker_model",
        "configuration_revision__llm_endpoint",
    ).get(pk=reservation.index_id)
    revision = candidate.configuration_revision
    configuration = build_assistant_configuration(revision)
    embedding_model = None
    if embedding_models is not None:
        embedding_model = embedding_models.get(configuration.embedding_model_name)
    if embedding_model is None:
        embedding_model = create_embedding_model(configuration.embedding_model_name)
        if embedding_models is not None:
            embedding_models[configuration.embedding_model_name] = embedding_model
    return build_candidate_index(
        configuration,
        create_vector_store(
            VectorStoreConfiguration(
                implementation=revision.vector_store_implementation,
                storage_identifier=candidate.storage_identifier,
                storage_metadata=dict(candidate.storage_metadata),
            )
        ),
        candidate,
        versions,
        target_version,
        embedding_model,
    )


def mark_candidates_failed(
    reservations: list[CandidateIndexReservation],
    error: Exception,
) -> None:
    completed_at = timezone.now()
    indexes = KnowledgeBaseIndex.objects.select_related(
        "configuration_revision"
    ).filter(pk__in=[reservation.index_id for reservation in reservations])
    for index in indexes:
        index.status = KnowledgeBaseIndex.Status.FAILED
        index.completed_at = completed_at
        index.error_message = str(error)
        index.save(update_fields=["status", "completed_at", "error_message"])
        _delete_candidate_storage(index, error)


def promote_candidate_index(
    reservation: CandidateIndexReservation,
    knowledge_base: KnowledgeBase,
    candidate: KnowledgeBaseIndex,
    completed_at: datetime,
) -> None:
    if candidate.knowledge_base_id != knowledge_base.pk:
        raise ValueError("Kandidat indeksa ne pripada odabranoj bazi znanja.")
    if candidate.pk != reservation.index_id:
        raise ValueError("Rezervisani i izgrađeni indeks se ne podudaraju.")
    if reservation.previous_index_id is not None:
        KnowledgeBaseIndex.objects.filter(
            pk=reservation.previous_index_id,
            status=KnowledgeBaseIndex.Status.READY,
        ).update(status=KnowledgeBaseIndex.Status.ARCHIVED)
    candidate.status = KnowledgeBaseIndex.Status.READY
    candidate.completed_at = completed_at
    candidate.error_message = ""
    candidate.save(update_fields=["status", "completed_at", "error_message"])
    knowledge_base.active_index = candidate
    knowledge_base.save(update_fields=["active_index"])


def _delete_candidate_storage(
    candidate: KnowledgeBaseIndex,
    error: Exception,
) -> None:
    try:
        create_vector_store(
            VectorStoreConfiguration(
                implementation=(
                    candidate.configuration_revision.vector_store_implementation
                ),
                storage_identifier=candidate.storage_identifier,
                storage_metadata=dict(candidate.storage_metadata),
            )
        ).delete()
    except Exception as cleanup_error:
        candidate.error_message = f"{error}\nBrisanje pohrane neuspješnog indeksa nije uspjelo: {cleanup_error}"
        candidate.save(update_fields=["error_message"])
