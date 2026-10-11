from dataclasses import dataclass

from django.db import transaction
from django.utils import timezone

from knowledge.exceptions import (
    DocumentHasNoActiveVersionError,
    KnowledgeBaseBusyError,
    KnowledgeBaseNotConfiguredError,
    KnowledgeBaseRebuildError,
)
from knowledge.models import (
    Document,
    DocumentVersion,
    KnowledgeBase,
    KnowledgeBaseDocument,
    KnowledgeBaseIndex,
)
from knowledge.services.index_rebuild import (
    CandidateIndexReservation,
    build_reserved_candidate,
    mark_candidates_failed,
    promote_candidate_index,
    reserve_candidate_index,
)
from knowledge.services.knowledge_bases import get_active_revision


@dataclass(frozen=True)
class DocumentMembershipResult:
    link: KnowledgeBaseDocument
    created: bool


@dataclass(frozen=True)
class BulkDocumentMembershipResult:
    links: tuple[KnowledgeBaseDocument, ...]
    created_count: int

    @property
    def existing_count(self) -> int:
        return len(self.links) - self.created_count


@dataclass(frozen=True)
class MembershipRebuild:
    candidate: CandidateIndexReservation
    previous_document_ids: frozenset[int]
    target_document_ids: frozenset[int]


def get_knowledge_base_for_functionality(code: str) -> KnowledgeBase:
    try:
        return KnowledgeBase.objects.select_related("functionality").get(
            functionality__code=code,
            functionality__is_active=True,
        )
    except KnowledgeBase.DoesNotExist as error:
        raise KnowledgeBaseNotConfiguredError(
            f"Funkcionalnost {code!r} nema aktivnu bazu znanja."
        ) from error


def _reserve_rebuild(
    functionality_code: str,
    added_document_ids: set[int] | None = None,
    removed_document_ids: set[int] | None = None,
) -> MembershipRebuild | None:
    added_document_ids = added_document_ids or set()
    removed_document_ids = removed_document_ids or set()
    with transaction.atomic():
        knowledge_base = get_knowledge_base_for_functionality(functionality_code)
        knowledge_base = (
            KnowledgeBase.objects.select_for_update(of=("self",))
            .select_related(
                "functionality__active_configuration__current_revision__embedding_model",
                "functionality__active_configuration__current_revision__reranker_model",
                "functionality__active_configuration__current_revision__llm_endpoint",
            )
            .get(pk=knowledge_base.pk)
        )
        if knowledge_base.indexes.filter(
            status=KnowledgeBaseIndex.Status.PROCESSING
        ).exists():
            raise KnowledgeBaseBusyError(
                "Dokumente nije moguće mijenjati dok se baza znanja ponovo izgrađuje."
            )

        previous_document_ids = frozenset(
            knowledge_base.document_links.values_list("document_id", flat=True)
        )
        target_document_ids = frozenset(
            (previous_document_ids | added_document_ids) - removed_document_ids
        )
        if target_document_ids == previous_document_ids:
            return None

        eligible_document_ids = set(
            Document.objects.filter(
                pk__in=target_document_ids,
                is_active=True,
                versions__is_active=True,
            ).values_list("pk", flat=True)
        )
        if eligible_document_ids != set(target_document_ids):
            raise DocumentHasNoActiveVersionError(
                "Svaki dokument u bazi znanja mora biti aktivan i imati aktivnu verziju."
            )

        revision = get_active_revision(knowledge_base)
        return MembershipRebuild(
            candidate=reserve_candidate_index(knowledge_base, revision),
            previous_document_ids=previous_document_ids,
            target_document_ids=target_document_ids,
        )


def _build_rebuild(reservation: MembershipRebuild) -> None:
    versions = (
        DocumentVersion.objects.filter(
            document_id__in=reservation.target_document_ids,
            document__is_active=True,
            is_active=True,
        )
        .select_related("document")
        .order_by("document_id", "version_number")
    )
    build_reserved_candidate(
        reservation.candidate,
        versions,
        None,
    )


def _mark_rebuild_failed(reservation: MembershipRebuild, error: Exception) -> None:
    mark_candidates_failed([reservation.candidate], error)


def _promote_rebuild(
    reservation: MembershipRebuild,
    added_by,
) -> tuple[KnowledgeBaseDocument, ...]:
    with transaction.atomic():
        knowledge_base = (
            KnowledgeBase.objects.select_for_update(of=("self",))
            .select_related("functionality__active_configuration__current_revision")
            .get(pk=reservation.candidate.knowledge_base_id)
        )
        candidate = KnowledgeBaseIndex.objects.select_for_update().get(
            pk=reservation.candidate.index_id
        )
        current_document_ids = frozenset(
            knowledge_base.document_links.values_list("document_id", flat=True)
        )
        revision = get_active_revision(knowledge_base)
        if (
            candidate.status != KnowledgeBaseIndex.Status.PROCESSING
            or knowledge_base.active_index_id
            != reservation.candidate.previous_index_id
            or current_document_ids != reservation.previous_document_ids
            or revision.pk != reservation.candidate.revision_id
        ):
            raise KnowledgeBaseBusyError(
                "Baza znanja se promijenila tokom izgradnje novog indeksa."
            )

        removed_ids = current_document_ids - reservation.target_document_ids
        added_ids = reservation.target_document_ids - current_document_ids
        knowledge_base.document_links.filter(document_id__in=removed_ids).delete()
        KnowledgeBaseDocument.objects.bulk_create(
            [
                KnowledgeBaseDocument(
                    knowledge_base=knowledge_base,
                    document_id=document_id,
                    added_by=added_by,
                )
                for document_id in added_ids
            ]
        )
        promote_candidate_index(
            reservation.candidate,
            knowledge_base,
            candidate,
            timezone.now(),
        )
        return tuple(
            knowledge_base.document_links.filter(
                document_id__in=reservation.target_document_ids
            )
        )


def _apply_membership_change(
    functionality_code: str,
    added_by,
    added_document_ids: set[int] | None = None,
    removed_document_ids: set[int] | None = None,
) -> tuple[KnowledgeBaseDocument, ...] | None:
    reservation = _reserve_rebuild(
        functionality_code,
        added_document_ids,
        removed_document_ids,
    )
    if reservation is None:
        return None
    try:
        _build_rebuild(reservation)
        return _promote_rebuild(reservation, added_by)
    except Exception as error:
        _mark_rebuild_failed(reservation, error)
        raise KnowledgeBaseRebuildError(
            "Ponovna izgradnja baze znanja nije uspjela. Prethodni indeks ostaje aktivan."
        ) from error


def add_document_to_functionality(
    document: Document,
    functionality_code: str,
    added_by,
) -> DocumentMembershipResult:
    result = add_documents_to_functionality(
        (document,), functionality_code, added_by
    )
    return DocumentMembershipResult(
        link=result.links[0],
        created=result.created_count == 1,
    )


def add_documents_to_functionality(
    documents,
    functionality_code: str,
    added_by,
) -> BulkDocumentMembershipResult:
    documents = tuple(documents)
    document_ids = {document.pk for document in documents}
    existing_ids = set(
        KnowledgeBaseDocument.objects.filter(
            knowledge_base__functionality__code=functionality_code,
            document_id__in=document_ids,
        ).values_list("document_id", flat=True)
    )
    links = _apply_membership_change(
        functionality_code,
        added_by,
        added_document_ids=document_ids,
    )
    if links is None:
        links = tuple(
            KnowledgeBaseDocument.objects.filter(
                knowledge_base__functionality__code=functionality_code,
                document_id__in=document_ids,
            )
        )
    requested_links = tuple(link for link in links if link.document_id in document_ids)
    return BulkDocumentMembershipResult(
        links=requested_links,
        created_count=len(document_ids - existing_ids),
    )


def remove_documents_from_functionality(documents, functionality_code: str) -> None:
    _apply_membership_change(
        functionality_code,
        None,
        removed_document_ids={document.pk for document in documents},
    )


def ensure_document_change_allowed(document: Document) -> None:
    knowledge_bases = list(
        KnowledgeBase.objects.select_for_update()
        .filter(documents=document)
        .order_by("pk")
    )
    if any(
        knowledge_base.indexes.filter(
            status=KnowledgeBaseIndex.Status.PROCESSING
        ).exists()
        for knowledge_base in knowledge_bases
    ):
        raise KnowledgeBaseBusyError(
            "Dokument nije moguće mijenjati dok se baza znanja ponovo izgrađuje."
        )
