from dataclasses import dataclass

from django.db import transaction
from django.utils import timezone

from accounts.models import User
from knowledge.models import DocumentVersion, KnowledgeBase, KnowledgeBaseIndex
from knowledge.services.index_rebuild import (
    CandidateIndexReservation,
    build_reserved_candidate,
    mark_candidates_failed,
    promote_candidate_index,
    reserve_candidate_index,
)
from runtime_config.exceptions import (
    DraftRevisionRequiredError,
    RevisionActivationConflictError,
    RevisionActivationFailedError,
)
from runtime_config.models import (
    ConfigurationProfile,
    ConfigurationRevision,
    Functionality,
)
from runtime_config.services.revision_impact import calculate_revision_impact
from runtime_config.services.revision_validation import validate_revision


@dataclass(frozen=True)
class ActivationReservation:
    revision_id: int
    candidate: CandidateIndexReservation
    previous_profile_id: int | None
    previous_revision_id: int | None
    activated_by_id: int | None


@dataclass(frozen=True)
class RevisionActivationResult:
    revision_id: int
    functionality_code: str
    reindexed: bool
    active_index_id: int | None


def _locked_activation_context(revision_id: int):
    revision = (
        ConfigurationRevision.objects.select_for_update(of=("self",))
        .select_related(
            "configuration",
            "llm_endpoint",
            "knowledge_settings__embedding_model",
            "knowledge_settings__reranker_model",
        )
        .get(pk=revision_id)
    )
    profile = ConfigurationProfile.objects.select_for_update().get(
        pk=revision.configuration_id
    )
    if not profile.is_active:
        raise RevisionActivationConflictError(
            "Reviziju neaktivnog konfiguracijskog profila nije moguće aktivirati."
        )
    functionality = Functionality.objects.select_for_update().get(
        pk=profile.functionality_id
    )
    knowledge_base = None
    if functionality.uses_knowledge_base:
        try:
            knowledge_base = KnowledgeBase.objects.select_for_update().get(
                functionality=functionality
            )
        except KnowledgeBase.DoesNotExist as error:
            raise RevisionActivationConflictError(
                "Funkcionalnost nema bazu znanja."
            ) from error
    return revision, profile, functionality, knowledge_base


def _ensure_activatable(revision: ConfigurationRevision) -> None:
    if revision.status not in {
        ConfigurationRevision.Status.DRAFT,
        ConfigurationRevision.Status.ARCHIVED,
    }:
        raise DraftRevisionRequiredError(
            "Aktivirati se može samo nacrt ili arhivirana revizija."
        )
    validate_revision(revision)


def _archive_previous_revision(
    previous_revision_id: int | None,
    activated_revision_id: int,
) -> None:
    if previous_revision_id and previous_revision_id != activated_revision_id:
        ConfigurationRevision.objects.filter(
            pk=previous_revision_id,
            status=ConfigurationRevision.Status.READY,
        ).update(status=ConfigurationRevision.Status.ARCHIVED)


def _promote_revision(
    revision: ConfigurationRevision,
    profile: ConfigurationProfile,
    functionality: Functionality,
    previous_revision_id: int | None,
    activated_by_id: int | None,
) -> None:
    if revision.configuration_id != profile.pk:
        raise RevisionActivationConflictError(
            "Revizija ne pripada konfiguracijskom profilu koji se aktivira."
        )
    if profile.functionality_id != functionality.pk:
        raise RevisionActivationConflictError(
            "Konfiguracijski profil ne pripada funkcionalnosti koja se aktivira."
        )
    _archive_previous_revision(previous_revision_id, revision.pk)
    revision.status = ConfigurationRevision.Status.READY
    revision.activated_by_id = activated_by_id
    revision.activated_at = timezone.now()
    revision.activation_error = ""
    revision.save(
        update_fields=[
            "status",
            "activated_by",
            "activated_at",
            "activation_error",
        ]
    )
    profile.current_revision = revision
    profile.save(update_fields=["current_revision", "updated_at"])
    functionality.active_configuration = profile
    functionality.save(update_fields=["active_configuration", "updated_at"])


def _activate_without_reindex(
    revision_id: int,
    activated_by_id: int | None,
) -> RevisionActivationResult:
    with transaction.atomic():
        revision, profile, functionality, knowledge_base = _locked_activation_context(
            revision_id
        )
        _ensure_activatable(revision)
        impact = calculate_revision_impact(revision)
        if impact.requires_reindex:
            raise RevisionActivationConflictError(
                "Revizija zahtijeva ponovnu izgradnju indeksa."
            )
        if (
            knowledge_base is not None
            and knowledge_base.indexes.filter(
                status=KnowledgeBaseIndex.Status.PROCESSING
            ).exists()
        ):
            raise RevisionActivationConflictError(
                "Operacija nad indeksom baze znanja je već u toku."
            )
        previous_revision_id = impact.active_revision_id
        _promote_revision(
            revision,
            profile,
            functionality,
            previous_revision_id,
            activated_by_id,
        )
        return RevisionActivationResult(
            revision_id=revision.pk,
            functionality_code=functionality.code,
            reindexed=False,
            active_index_id=(
                knowledge_base.active_index_id if knowledge_base is not None else None
            ),
        )


def _reserve_candidate(
    revision_id: int,
    activated_by_id: int | None,
) -> ActivationReservation:
    with transaction.atomic():
        revision, profile, functionality, knowledge_base = _locked_activation_context(
            revision_id
        )
        if knowledge_base is None:
            raise RevisionActivationConflictError(
                "Funkcionalnost ne koristi bazu znanja."
            )
        _ensure_activatable(revision)
        impact = calculate_revision_impact(revision)
        if not impact.requires_reindex:
            raise RevisionActivationConflictError(
                "Revizija ne zahtijeva ponovnu izgradnju indeksa."
            )
        if knowledge_base.indexes.filter(
            status=KnowledgeBaseIndex.Status.PROCESSING
        ).exists():
            raise RevisionActivationConflictError(
                "Operacija nad indeksom baze znanja je već u toku."
            )

        candidate = reserve_candidate_index(knowledge_base, revision)
        revision.status = ConfigurationRevision.Status.PROCESSING
        revision.activation_error = ""
        revision.save(update_fields=["status", "activation_error"])
        return ActivationReservation(
            revision_id=revision.pk,
            candidate=candidate,
            previous_profile_id=functionality.active_configuration_id,
            previous_revision_id=impact.active_revision_id,
            activated_by_id=activated_by_id,
        )


def _current_versions(knowledge_base_id: int):
    return (
        DocumentVersion.objects.filter(
            document__knowledge_bases=knowledge_base_id,
            document__is_active=True,
            is_current=True,
        )
        .select_related("document")
        .order_by("document_id", "version_number")
    )


def _build_candidate(reservation: ActivationReservation) -> None:
    build_reserved_candidate(
        reservation.candidate,
        _current_versions(reservation.candidate.knowledge_base_id),
        None,
    )


def _promote_candidate(
    reservation: ActivationReservation,
) -> RevisionActivationResult:
    with transaction.atomic():
        revision, profile, functionality, knowledge_base = _locked_activation_context(
            reservation.revision_id
        )
        candidate = KnowledgeBaseIndex.objects.select_for_update().get(
            pk=reservation.candidate.index_id
        )
        if revision.status != ConfigurationRevision.Status.PROCESSING:
            raise RevisionActivationConflictError("Revizija više ne čeka aktivaciju.")
        if candidate.status != KnowledgeBaseIndex.Status.PROCESSING:
            raise RevisionActivationConflictError(
                "Novi indeks više nije moguće aktivirati."
            )
        if (
            functionality.active_configuration_id != reservation.previous_profile_id
            or knowledge_base.active_index_id != reservation.candidate.previous_index_id
        ):
            raise RevisionActivationConflictError(
                "Aktivna konfiguracija se promijenila tokom izgradnje indeksa."
            )
        current_revision_id = (
            functionality.active_configuration.current_revision_id
            if functionality.active_configuration_id
            else None
        )
        if current_revision_id != reservation.previous_revision_id:
            raise RevisionActivationConflictError(
                "Aktivna revizija se promijenila tokom izgradnje indeksa."
            )

        _promote_revision(
            revision,
            profile,
            functionality,
            reservation.previous_revision_id,
            reservation.activated_by_id,
        )
        promote_candidate_index(
            reservation.candidate,
            knowledge_base,
            candidate,
            timezone.now(),
        )
        return RevisionActivationResult(
            revision_id=revision.pk,
            functionality_code=functionality.code,
            reindexed=True,
            active_index_id=candidate.pk,
        )


def _mark_activation_failed(
    reservation: ActivationReservation,
    error: Exception,
) -> None:
    mark_candidates_failed([reservation.candidate], error)
    ConfigurationRevision.objects.filter(
        pk=reservation.revision_id,
        status=ConfigurationRevision.Status.PROCESSING,
    ).update(
        status=ConfigurationRevision.Status.FAILED,
        activation_error=str(error),
    )


def recover_interrupted_activation(revision_id: int) -> None:
    message = "Prekinuta aktivacija je označena kao neuspješna."
    with transaction.atomic():
        revision = ConfigurationRevision.objects.select_for_update().get(pk=revision_id)
        if revision.status != ConfigurationRevision.Status.PROCESSING:
            raise RevisionActivationConflictError(
                "Oporaviti se može samo revizija čija je obrada u toku."
            )
        try:
            candidate = (
                KnowledgeBaseIndex.objects.select_for_update()
                .select_related("configuration_revision")
                .get(
                    configuration_revision=revision,
                    status=KnowledgeBaseIndex.Status.PROCESSING,
                )
            )
        except KnowledgeBaseIndex.DoesNotExist as error:
            raise RevisionActivationConflictError(
                "Revizija nema indeks čija je obrada u toku."
            ) from error
        revision.status = ConfigurationRevision.Status.FAILED
        revision.activation_error = message
        revision.save(update_fields=["status", "activation_error"])
        candidate.status = KnowledgeBaseIndex.Status.FAILED
        candidate.completed_at = timezone.now()
        candidate.error_message = message
        candidate.save(update_fields=["status", "completed_at", "error_message"])
    mark_candidates_failed(
        [
            CandidateIndexReservation(
                knowledge_base_id=candidate.knowledge_base_id,
                index_id=candidate.pk,
                revision_id=revision.pk,
                previous_index_id=None,
            )
        ],
        RuntimeError(message),
    )


def activate_revision(
    revision_id: int,
    activated_by: User | None,
) -> RevisionActivationResult:
    revision = ConfigurationRevision.objects.select_related(
        "configuration__functionality__active_configuration__current_revision",
        "configuration__functionality__knowledge_base__active_index",
        "llm_endpoint",
        "knowledge_settings__embedding_model",
        "knowledge_settings__reranker_model",
    ).get(pk=revision_id)
    _ensure_activatable(revision)
    activated_by_id = activated_by.pk if activated_by else None
    if not calculate_revision_impact(revision).requires_reindex:
        return _activate_without_reindex(revision_id, activated_by_id)

    reservation = _reserve_candidate(revision_id, activated_by_id)
    try:
        _build_candidate(reservation)
        return _promote_candidate(reservation)
    except RevisionActivationConflictError as error:
        _mark_activation_failed(reservation, error)
        raise
    except Exception as error:
        _mark_activation_failed(reservation, error)
        raise RevisionActivationFailedError(
            "Aktivacija revizije nije uspjela. Prethodna konfiguracija ostaje aktivna."
        ) from error
