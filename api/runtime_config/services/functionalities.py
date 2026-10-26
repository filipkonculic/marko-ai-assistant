from django.db import transaction

from knowledge.models import KnowledgeBase, KnowledgeBaseIndex
from runtime_config.exceptions import FunctionalityBusyError
from runtime_config.models import ConfigurationRevision, Functionality


@transaction.atomic
def deactivate_functionality(functionality: Functionality) -> None:
    locked_functionality = Functionality.objects.select_for_update().get(
        pk=functionality.pk
    )
    knowledge_base = (
        KnowledgeBase.objects.select_for_update()
        .filter(functionality=locked_functionality)
        .first()
    )
    activation_processing = ConfigurationRevision.objects.filter(
        configuration__functionality=locked_functionality,
        status=ConfigurationRevision.Status.PROCESSING,
    ).exists()
    rebuild_processing = bool(
        knowledge_base
        and knowledge_base.indexes.filter(
            status=KnowledgeBaseIndex.Status.PROCESSING
        ).exists()
    )
    if activation_processing or rebuild_processing:
        raise FunctionalityBusyError(
            "Funkcionalnost nije moguće deaktivirati dok je aktivacija ili "
            "ponovna izgradnja indeksa u toku."
        )
    locked_functionality.is_active = False
    locked_functionality.save(update_fields=["is_active", "updated_at"])
