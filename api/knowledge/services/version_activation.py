from dataclasses import dataclass

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from knowledge.exceptions import (
    DocumentVersionAlreadyCurrentError,
    KnowledgeBaseBusyError,
    KnowledgeBaseRebuildError,
)
from knowledge.models import DocumentVersion, KnowledgeBase, KnowledgeBaseIndex
from knowledge.services.index_rebuild import (
    CandidateIndexReservation,
    build_reserved_candidate,
    mark_candidates_failed,
    promote_candidate_index,
    reserve_candidate_index,
)
from knowledge.services.knowledge_bases import get_active_revision
from knowledge.services.versioning import set_current_version
from runtime_config.exceptions import FunctionalityNotConfiguredError


@dataclass(frozen=True)
class DocumentVersionActivationResult:
    version_id: int
    chunk_count: int
    knowledge_base_count: int


def _reserve_candidates(
    version: DocumentVersion,
) -> list[CandidateIndexReservation]:
    with transaction.atomic():
        locked_version = DocumentVersion.objects.select_for_update().get(pk=version.pk)
        if locked_version.is_current:
            raise DocumentVersionAlreadyCurrentError(
                "Odabrana verzija dokumenta je već trenutna."
            )
        knowledge_base_ids = list(
            KnowledgeBase.objects.select_for_update()
            .filter(
                documents=locked_version.document,
                functionality__is_active=True,
            )
            .order_by("pk")
            .values_list("pk", flat=True)
        )
        knowledge_bases = list(
            KnowledgeBase.objects.select_related(
                "functionality__active_configuration__"
                "current_revision__knowledge_settings__embedding_model",
                "functionality__active_configuration__current_revision__knowledge_settings__reranker_model",
                "functionality__active_configuration__current_revision__llm_endpoint",
            )
            .filter(pk__in=knowledge_base_ids)
            .order_by("pk")
        )
        if not knowledge_bases:
            set_current_version(locked_version)
            return []
        busy_codes = [
            knowledge_base.functionality.code
            for knowledge_base in knowledge_bases
            if knowledge_base.indexes.filter(
                status=KnowledgeBaseIndex.Status.PROCESSING
            ).exists()
        ]
        if busy_codes:
            raise KnowledgeBaseBusyError(
                "Ponovna izgradnja indeksa je već u toku za: "
                + ", ".join(busy_codes)
                + "."
            )
        return [
            reserve_candidate_index(
                knowledge_base,
                get_active_revision(knowledge_base),
            )
            for knowledge_base in knowledge_bases
        ]


def _versions_for_candidate(
    candidate: CandidateIndexReservation,
    target_version: DocumentVersion,
):
    return (
        DocumentVersion.objects.filter(
            document__knowledge_bases=candidate.knowledge_base_id,
            document__is_active=True,
        )
        .filter(Q(pk=target_version.pk) | Q(is_current=True))
        .exclude(
            ~Q(pk=target_version.pk),
            document_id=target_version.document_id,
        )
        .select_related("document")
        .order_by("document_id", "version_number")
    )


def _promote_candidates(
    candidates: list[CandidateIndexReservation],
    version: DocumentVersion,
) -> None:
    with transaction.atomic():
        locked_version = DocumentVersion.objects.select_for_update().get(pk=version.pk)
        knowledge_bases = {
            knowledge_base.pk: knowledge_base
            for knowledge_base in KnowledgeBase.objects.select_for_update()
            .filter(pk__in=[candidate.knowledge_base_id for candidate in candidates])
            .order_by("pk")
        }
        indexes = {
            index.pk: index
            for index in KnowledgeBaseIndex.objects.select_for_update().filter(
                pk__in=[candidate.index_id for candidate in candidates],
                status=KnowledgeBaseIndex.Status.PROCESSING,
            )
        }
        if len(indexes) != len(candidates):
            raise KnowledgeBaseBusyError(
                "Jedan ili više novih indeksa više nije moguće aktivirati."
            )
        for candidate in candidates:
            knowledge_base = knowledge_bases[candidate.knowledge_base_id]
            if knowledge_base.active_index_id != candidate.previous_index_id:
                raise KnowledgeBaseBusyError(
                    "Aktivni indeks baze znanja se promijenio tokom ponovne izgradnje."
                )
            if get_active_revision(knowledge_base).pk != candidate.revision_id:
                raise FunctionalityNotConfiguredError(
                    "Aktivna konfiguracija se promijenila tokom izgradnje indeksa."
                )

        set_current_version(locked_version)
        completed_at = timezone.now()
        for candidate in candidates:
            promote_candidate_index(
                candidate,
                knowledge_bases[candidate.knowledge_base_id],
                indexes[candidate.index_id],
                completed_at,
            )


def activate_document_version(
    version: DocumentVersion,
) -> DocumentVersionActivationResult:
    candidates = _reserve_candidates(version)
    if not candidates:
        return DocumentVersionActivationResult(
            version_id=version.pk,
            chunk_count=0,
            knowledge_base_count=0,
        )

    embedding_models = {}
    target_chunk_count = 0
    try:
        for position, candidate in enumerate(candidates):
            result = build_reserved_candidate(
                candidate,
                _versions_for_candidate(candidate, version),
                version,
                embedding_models,
            )
            if position == 0:
                target_chunk_count = result.target_document_chunk_count
        _promote_candidates(candidates, version)
    except Exception as error:
        mark_candidates_failed(candidates, error)
        raise KnowledgeBaseRebuildError(
            "Verziju dokumenta nije moguće aktivirati. "
            "Prethodna verzija i indeksi ostaju u upotrebi."
        ) from error

    return DocumentVersionActivationResult(
        version_id=version.pk,
        chunk_count=target_chunk_count,
        knowledge_base_count=len(candidates),
    )
