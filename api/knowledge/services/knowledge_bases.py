from knowledge.models import KnowledgeBase
from runtime_config.exceptions import FunctionalityNotConfiguredError
from runtime_config.models import ConfigurationRevision


def get_active_revision(knowledge_base: KnowledgeBase) -> ConfigurationRevision:
    functionality = knowledge_base.functionality
    if not functionality.uses_knowledge_base:
        raise FunctionalityNotConfiguredError(
            f"Funkcionalnost {functionality.code!r} ne koristi bazu znanja."
        )
    configuration = functionality.active_configuration
    revision = configuration.current_revision if configuration else None
    if configuration is None or configuration.functionality_id != functionality.pk:
        raise FunctionalityNotConfiguredError(
            f"Funkcionalnost {functionality.code!r} nema ispravnu aktivnu konfiguraciju."
        )
    if revision is None or revision.configuration_id != configuration.pk:
        raise FunctionalityNotConfiguredError(
            f"Funkcionalnost {functionality.code!r} nema ispravnu aktivnu reviziju."
        )
    if revision.status != ConfigurationRevision.Status.READY:
        raise FunctionalityNotConfiguredError(
            f"Revizija funkcionalnosti {functionality.code!r} nije spremna."
        )
    return revision
