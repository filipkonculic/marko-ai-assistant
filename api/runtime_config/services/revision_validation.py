import math

from django.core.exceptions import ValidationError

from runtime_config.models import (
    ConfigurationRevision,
    KnowledgeBaseRevisionSettings,
)
from vector.configuration import is_supported_vector_store


def _add_error(errors: dict[str, list[str]], field: str, message: str) -> None:
    errors.setdefault(field, []).append(message)


def _validate_required_text(
    revision: ConfigurationRevision,
    errors: dict[str, list[str]],
    complete: bool,
) -> None:
    if not complete:
        return
    for field in ("llm_model_name",):
        if not getattr(revision, field).strip():
            _add_error(errors, field, "Polje ne smije biti prazno.")


def _validate_model_dependencies(
    revision: ConfigurationRevision,
    errors: dict[str, list[str]],
    complete: bool,
) -> None:
    for field in ("llm_endpoint",):
        value = getattr(revision, field)
        if value is None and complete:
            _add_error(errors, field, "Polje je obavezno.")
    if revision.llm_endpoint is not None and not revision.llm_endpoint.is_active:
        _add_error(errors, "llm_endpoint", "Odabrana vrijednost nije aktivna.")


def _validate_positive_integers(
    revision: ConfigurationRevision,
    errors: dict[str, list[str]],
    complete: bool,
) -> None:
    fields = ("llm_max_tokens", "llm_timeout_seconds")
    for field in fields:
        value = getattr(revision, field)
        if value is None and complete:
            _add_error(errors, field, "Polje je obavezno.")
        elif value is not None and (
            not isinstance(value, int) or isinstance(value, bool) or value <= 0
        ):
            _add_error(errors, field, "Vrijednost mora biti pozitivan cijeli broj.")


def _validate_temperature(
    revision: ConfigurationRevision,
    errors: dict[str, list[str]],
    complete: bool,
) -> None:
    value = revision.llm_temperature
    if value is None:
        if complete:
            _add_error(errors, "llm_temperature", "Polje je obavezno.")
    elif not isinstance(value, (int, float)):
        _add_error(errors, "llm_temperature", "Vrijednost mora biti broj.")
    elif not math.isfinite(value):
        _add_error(errors, "llm_temperature", "Vrijednost mora biti konačan broj.")
    elif value < 0:
        _add_error(errors, "llm_temperature", "Vrijednost ne smije biti negativna.")


def _validate_optional_scores(
    settings: KnowledgeBaseRevisionSettings,
    errors: dict[str, list[str]],
) -> None:
    for field in ("min_relevance_score", "min_rerank_score", "rerank_score_margin"):
        value = getattr(settings, field)
        if value is not None and not isinstance(value, (int, float)):
            _add_error(errors, field, "Vrijednost mora biti broj.")
        elif value is not None and not math.isfinite(value):
            _add_error(errors, field, "Vrijednost mora biti konačan broj.")


def _validate_reranking(
    settings: KnowledgeBaseRevisionSettings,
    errors: dict[str, list[str]],
    complete: bool,
) -> None:
    if not settings.use_reranking:
        if settings.use_rerank_score_margin:
            _add_error(
                errors,
                "use_rerank_score_margin",
                "Margina rezultata zahtijeva uključeno ponovno rangiranje.",
            )
            _validate_rerank_margin(settings, errors, complete)
        return

    top_k = settings.rerank_top_k
    if top_k is None and complete:
        _add_error(
            errors,
            "rerank_top_k",
            "Polje je obavezno kada je ponovno rangiranje uključeno.",
        )
    elif top_k is not None and (
        not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0
    ):
        _add_error(
            errors,
            "rerank_top_k",
            "Vrijednost mora biti pozitivan cijeli broj.",
        )

    if settings.reranker_model is None and complete:
        _add_error(
            errors,
            "reranker_model",
            "Model za ponovno rangiranje je obavezan kada je ponovno rangiranje uključeno.",
        )
    if (
        top_k is not None
        and settings.retrieval_top_k is not None
        and top_k > settings.retrieval_top_k
    ):
        _add_error(
            errors,
            "rerank_top_k",
            "Vrijednost ne smije biti veća od broja rezultata pretrage.",
        )

    if settings.use_rerank_score_margin:
        _validate_rerank_margin(settings, errors, complete)


def _validate_rerank_margin(
    settings: KnowledgeBaseRevisionSettings,
    errors: dict[str, list[str]],
    complete: bool,
) -> None:
    margin = settings.rerank_score_margin
    if margin is None and complete:
        _add_error(
            errors,
            "rerank_score_margin",
            "Margina rezultata je obavezna kada je filtriranje po margini uključeno.",
        )
    elif isinstance(margin, (int, float)) and margin < 0:
        _add_error(
            errors,
            "rerank_score_margin",
            "Vrijednost ne smije biti negativna.",
        )


def _validate_vector_store(
    settings: KnowledgeBaseRevisionSettings,
    errors: dict[str, list[str]],
    complete: bool,
) -> None:
    implementation = settings.vector_store_implementation
    if not implementation and complete:
        _add_error(errors, "vector_store_implementation", "Polje je obavezno.")
    elif implementation and not is_supported_vector_store(implementation):
        _add_error(
            errors,
            "vector_store_implementation",
            "Ova implementacija vektorske pohrane trenutno nije podržana.",
        )


def _validate_required_knowledge_text(
    settings: KnowledgeBaseRevisionSettings,
    errors: dict[str, list[str]],
    complete: bool,
) -> None:
    if not complete:
        return
    for field in ("system_prompt", "fallback_answer"):
        if not getattr(settings, field).strip():
            _add_error(errors, field, "Polje ne smije biti prazno.")


def _validate_knowledge_settings(
    revision: ConfigurationRevision,
    errors: dict[str, list[str]],
    complete: bool,
) -> None:
    settings = getattr(revision, "knowledge_settings", None)
    if not revision.configuration.functionality.uses_knowledge_base:
        if settings is not None:
            _add_error(
                errors,
                "knowledge_settings",
                "Funkcionalnost ne koristi bazu znanja.",
            )
        return
    if settings is None:
        _add_error(
            errors,
            "knowledge_settings",
            "Postavke baze znanja nisu konfigurirane.",
        )
        return

    _validate_required_knowledge_text(settings, errors, complete)
    if settings.embedding_model is None and complete:
        _add_error(errors, "embedding_model", "Polje je obavezno.")
    for field in ("retrieval_top_k", "chunk_size"):
        value = getattr(settings, field)
        if value is None and complete:
            _add_error(errors, field, "Polje je obavezno.")
        elif value is not None and (
            not isinstance(value, int) or isinstance(value, bool) or value <= 0
        ):
            _add_error(errors, field, "Vrijednost mora biti pozitivan cijeli broj.")
    _validate_optional_scores(settings, errors)
    _validate_reranking(settings, errors, complete)
    _validate_vector_store(settings, errors, complete)


def _validate_revision(
    revision: ConfigurationRevision,
    *,
    complete: bool,
) -> None:
    errors: dict[str, list[str]] = {}
    _validate_required_text(revision, errors, complete)
    _validate_model_dependencies(revision, errors, complete)
    _validate_positive_integers(revision, errors, complete)
    _validate_temperature(revision, errors, complete)
    _validate_knowledge_settings(revision, errors, complete)

    if errors:
        raise ValidationError(errors)


def validate_draft_revision(revision: ConfigurationRevision) -> None:
    _validate_revision(revision, complete=False)


def validate_revision(revision: ConfigurationRevision) -> None:
    _validate_revision(revision, complete=True)
