from dataclasses import dataclass
from typing import Literal

from runtime_config.models import ConfigurationRevision, Functionality
from runtime_config.services.rag_state import resolve_rag_state

Availability = Literal["available", "unavailable"]
RebuildStatus = Literal["idle", "processing", "failed"]


@dataclass(frozen=True)
class FunctionalityState:
    availability: Availability
    rebuild_status: RebuildStatus


def _non_knowledge_state(functionality: Functionality) -> FunctionalityState:
    profile = functionality.active_configuration
    revision = profile.current_revision if profile and profile.is_active else None
    available = bool(
        revision
        and revision.status == ConfigurationRevision.Status.READY
        and revision.llm_endpoint
        and revision.llm_endpoint.is_active
    )
    return FunctionalityState(
        availability="available" if available else "unavailable",
        rebuild_status="idle",
    )


def resolve_functionality_state(functionality: Functionality) -> FunctionalityState:
    if not functionality.uses_knowledge_base:
        return _non_knowledge_state(functionality)
    rag_state = resolve_rag_state(functionality)
    return FunctionalityState(
        availability=rag_state.availability,
        rebuild_status=rag_state.rebuild_status,
    )
