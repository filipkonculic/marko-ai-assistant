from dataclasses import dataclass
from typing import Literal

from knowledge.models import KnowledgeBase, KnowledgeBaseIndex
from runtime_config.models import Functionality

Availability = Literal["available", "unavailable"]
RebuildStatus = Literal["idle", "processing", "failed"]


@dataclass(frozen=True)
class RagState:
    availability: Availability
    rebuild_status: RebuildStatus


def is_knowledge_base_available(knowledge_base: KnowledgeBase | None) -> bool:
    if knowledge_base is None or knowledge_base.active_index is None:
        return False
    return knowledge_base.active_index.status == KnowledgeBaseIndex.Status.READY


def resolve_rag_state(functionality: Functionality) -> RagState:
    cached = getattr(functionality, "_resolved_rag_state", None)
    if cached is not None:
        return cached

    knowledge_base = getattr(functionality, "knowledge_base", None)
    availability: Availability = (
        "available" if is_knowledge_base_available(knowledge_base) else "unavailable"
    )
    if knowledge_base is None:
        state = RagState(availability=availability, rebuild_status="idle")
        functionality._resolved_rag_state = state
        return state

    processing = getattr(functionality, "rag_rebuild_processing", None)
    if processing is None:
        processing = knowledge_base.indexes.filter(
            status=KnowledgeBaseIndex.Status.PROCESSING
        ).exists()
    if processing:
        state = RagState(availability=availability, rebuild_status="processing")
        functionality._resolved_rag_state = state
        return state

    if hasattr(functionality, "latest_rag_index_status"):
        latest_status = functionality.latest_rag_index_status
    else:
        latest_status = (
            knowledge_base.indexes.order_by("-created_at", "-id")
            .values_list("status", flat=True)
            .first()
        )
    rebuild_status: RebuildStatus = (
        "failed" if latest_status == KnowledgeBaseIndex.Status.FAILED else "idle"
    )
    state = RagState(availability=availability, rebuild_status=rebuild_status)
    functionality._resolved_rag_state = state
    return state
