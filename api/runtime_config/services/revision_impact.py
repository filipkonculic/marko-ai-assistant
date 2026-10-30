from dataclasses import asdict, dataclass

from runtime_config.models import ConfigurationRevision
from runtime_config.revision_fields import (
    COMMON_REVISION_EDITABLE_FIELDS,
    INDEX_RELEVANT_REVISION_FIELDS,
    KNOWLEDGE_REVISION_EDITABLE_FIELDS,
)


@dataclass(frozen=True)
class KnowledgeBaseImpact:
    id: int
    name: str
    active_index_id: int | None


@dataclass(frozen=True)
class RevisionImpact:
    revision_id: int
    functionality_code: str
    profile_id: int
    active_profile_id: int | None
    active_revision_id: int | None
    changed_fields: tuple[str, ...]
    index_relevant_changes: tuple[str, ...]
    requires_reindex: bool
    knowledge_bases: tuple[KnowledgeBaseImpact, ...]

    def as_dict(self) -> dict:
        return asdict(self)


def _comparable_value(revision: ConfigurationRevision, field: str):
    source = (
        revision.knowledge_settings
        if field in KNOWLEDGE_REVISION_EDITABLE_FIELDS
        else revision
    )
    if field in {"llm_endpoint", "embedding_model", "reranker_model"}:
        return getattr(source, f"{field}_id")
    return getattr(source, field)


def calculate_revision_impact(revision: ConfigurationRevision) -> RevisionImpact:
    profile = revision.configuration
    functionality = profile.functionality
    active_profile = functionality.active_configuration
    active_revision = active_profile.current_revision if active_profile else None

    editable_fields = COMMON_REVISION_EDITABLE_FIELDS
    if functionality.uses_knowledge_base:
        editable_fields += KNOWLEDGE_REVISION_EDITABLE_FIELDS
    if active_revision is None:
        changed_fields = editable_fields
    else:
        changed_fields = tuple(
            field
            for field in editable_fields
            if _comparable_value(revision, field)
            != _comparable_value(active_revision, field)
        )

    index_relevant_changes = tuple(
        field for field in INDEX_RELEVANT_REVISION_FIELDS if field in changed_fields
    )
    knowledge_base = (
        getattr(functionality, "knowledge_base", None)
        if functionality.uses_knowledge_base
        else None
    )
    knowledge_bases = (
        (
            KnowledgeBaseImpact(
                id=knowledge_base.pk,
                name=functionality.name,
                active_index_id=knowledge_base.active_index_id,
            ),
        )
        if knowledge_base is not None
        else ()
    )
    requires_reindex = bool(
        knowledge_base is not None
        and (index_relevant_changes or knowledge_base.active_index_id is None)
    )

    return RevisionImpact(
        revision_id=revision.pk,
        functionality_code=functionality.code,
        profile_id=profile.pk,
        active_profile_id=functionality.active_configuration_id,
        active_revision_id=active_revision.pk if active_revision else None,
        changed_fields=changed_fields,
        index_relevant_changes=index_relevant_changes,
        requires_reindex=requires_reindex,
        knowledge_bases=knowledge_bases,
    )
