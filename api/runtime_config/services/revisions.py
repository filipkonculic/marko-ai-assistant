from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Max

from accounts.models import User
from runtime_config.exceptions import (
    DraftRevisionAlreadyExistsError,
    DraftRevisionRequiredError,
    RevisionBaseRequiredError,
)
from runtime_config.models import (
    ConfigurationProfile,
    ConfigurationRevision,
    KnowledgeBaseRevisionSettings,
)
from runtime_config.revision_fields import (
    COMMON_REVISION_EDITABLE_FIELDS,
    KNOWLEDGE_REVISION_EDITABLE_FIELDS,
)
from runtime_config.services.revision_validation import (
    validate_draft_revision,
)

EDITABLE_FIELDS = frozenset((*COMMON_REVISION_EDITABLE_FIELDS, "knowledge_settings"))


def _common_copyable_values(revision: ConfigurationRevision) -> dict:
    values = {
        field: getattr(revision, field) for field in COMMON_REVISION_EDITABLE_FIELDS
    }
    llm_endpoint = values.pop("llm_endpoint")
    values["llm_endpoint_id"] = llm_endpoint.pk if llm_endpoint else None
    return values


def _knowledge_copyable_values(settings: KnowledgeBaseRevisionSettings) -> dict:
    values = {
        field: getattr(settings, field) for field in KNOWLEDGE_REVISION_EDITABLE_FIELDS
    }
    embedding_model = values.pop("embedding_model")
    values["embedding_model_id"] = embedding_model.pk if embedding_model else None
    reranker = values.pop("reranker_model")
    values["reranker_model_id"] = reranker.pk if reranker else None
    return values


def _create_knowledge_settings(
    revision: ConfigurationRevision,
    source: ConfigurationRevision | None = None,
) -> KnowledgeBaseRevisionSettings | None:
    if not revision.configuration.functionality.uses_knowledge_base:
        return None
    values = _knowledge_copyable_values(source.knowledge_settings) if source else {}
    return KnowledgeBaseRevisionSettings.objects.create(
        revision=revision,
        **values,
    )


def _create_draft(
    configuration: ConfigurationProfile,
    source: ConfigurationRevision | None,
    user: User,
) -> ConfigurationRevision:
    with transaction.atomic():
        locked_configuration = ConfigurationProfile.objects.select_for_update().get(
            pk=configuration.pk
        )
        if not locked_configuration.is_active:
            raise DraftRevisionRequiredError(
                "Nacrt nije moguće kreirati za neaktivan konfiguracijski profil."
            )
        if locked_configuration.revisions.filter(
            status=ConfigurationRevision.Status.DRAFT
        ).exists():
            raise DraftRevisionAlreadyExistsError(
                "Ovaj konfiguracijski profil već ima nacrt revizije."
            )
        if source is None:
            source = (
                locked_configuration.current_revision
                or locked_configuration.revisions.order_by("-version").first()
            )
        if source is None:
            raise RevisionBaseRequiredError(
                "Profil bez revizija zahtijeva početnu konfiguraciju."
            )
        if source.configuration_id != locked_configuration.pk:
            raise RevisionBaseRequiredError(
                "Osnovna revizija mora pripadati istom konfiguracijskom profilu."
            )

        next_version = (
            locked_configuration.revisions.aggregate(highest=Max("version"))["highest"]
            or 0
        ) + 1
        try:
            draft = ConfigurationRevision.objects.create(
                configuration=locked_configuration,
                version=next_version,
                status=ConfigurationRevision.Status.DRAFT,
                based_on=source,
                created_by=user,
                **_common_copyable_values(source),
            )
            _create_knowledge_settings(draft, source)
            return draft
        except IntegrityError as error:
            raise DraftRevisionAlreadyExistsError(
                "Nacrt revizije je u međuvremenu već kreiran."
            ) from error


def create_draft_revision(
    configuration: ConfigurationProfile,
    user: User,
) -> ConfigurationRevision:
    return _create_draft(configuration, source=None, user=user)


def create_empty_draft_revision(
    configuration: ConfigurationProfile,
    user: User,
) -> ConfigurationRevision:
    with transaction.atomic():
        locked_configuration = ConfigurationProfile.objects.select_for_update().get(
            pk=configuration.pk
        )
        if not locked_configuration.is_active:
            raise DraftRevisionRequiredError(
                "Nacrt nije moguće kreirati za neaktivan konfiguracijski profil."
            )
        if locked_configuration.revisions.exists():
            raise RevisionBaseRequiredError(
                "Početni nacrt može se kreirati samo za profil bez revizija."
            )
        draft = ConfigurationRevision.objects.create(
            configuration=locked_configuration,
            version=1,
            status=ConfigurationRevision.Status.DRAFT,
            created_by=user,
        )
        _create_knowledge_settings(draft)
        return draft


def update_draft_revision(
    revision: ConfigurationRevision,
    changes: dict,
) -> ConfigurationRevision:
    unknown_fields = set(changes) - EDITABLE_FIELDS
    if unknown_fields:
        raise ValidationError(
            {field: ["Ovo polje nije moguće mijenjati."] for field in unknown_fields}
        )

    with transaction.atomic():
        draft = ConfigurationRevision.objects.select_for_update().get(pk=revision.pk)
        if not draft.configuration.is_active:
            raise DraftRevisionRequiredError(
                "Nacrt neaktivnog konfiguracijskog profila nije moguće mijenjati."
            )
        if draft.status != ConfigurationRevision.Status.DRAFT:
            raise DraftRevisionRequiredError("Mijenjati se može samo nacrt revizije.")

        common_changes = {
            field: value
            for field, value in changes.items()
            if field in COMMON_REVISION_EDITABLE_FIELDS
        }
        includes_knowledge_settings = "knowledge_settings" in changes
        knowledge_changes = changes.get("knowledge_settings", {})
        for field, value in common_changes.items():
            setattr(draft, field, value)
        knowledge_settings = getattr(draft, "knowledge_settings", None)
        if includes_knowledge_settings and knowledge_settings is None:
            raise ValidationError(
                {"knowledge_settings": ["Funkcionalnost ne koristi bazu znanja."]}
            )
        for field, value in knowledge_changes.items():
            setattr(knowledge_settings, field, value)
        validate_draft_revision(draft)
        if common_changes:
            draft.save(update_fields=sorted(common_changes))
        if knowledge_changes:
            knowledge_settings.save(update_fields=sorted(knowledge_changes))
        return draft
