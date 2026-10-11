import math

from django.core.exceptions import ValidationError

from runtime_config.models import ConfigurationRevision
from vector.configuration import is_supported_vector_store


def _add_error(errors: dict[str, list[str]], field: str, message: str) -> None:
    errors.setdefault(field, []).append(message)


def _validate_revision(revision: ConfigurationRevision, *, complete: bool) -> None:
    errors: dict[str, list[str]] = {}

    if complete:
        for field in ("system_rules", "fallback_answer", "llm_model_name"):
            if not getattr(revision, field).strip():
                _add_error(errors, field, "Polje ne smije biti prazno.")

    for field in ("llm_endpoint", "embedding_model"):
        value = getattr(revision, field)
        if value is None:
            if complete:
                _add_error(errors, field, "Polje je obavezno.")
        elif not value.is_active:
            _add_error(errors, field, "Odabrana vrijednost nije aktivna.")

    for field in (
        "llm_max_tokens",
        "llm_timeout_seconds",
        "retrieval_top_k",
        "chunk_size",
    ):
        value = getattr(revision, field)
        if value is None:
            if complete:
                _add_error(errors, field, "Polje je obavezno.")
        elif not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            _add_error(errors, field, "Vrijednost mora biti pozitivan cijeli broj.")

    if revision.llm_temperature is None:
        if complete:
            _add_error(errors, "llm_temperature", "Polje je obavezno.")
    elif not isinstance(revision.llm_temperature, (int, float)):
        _add_error(errors, "llm_temperature", "Vrijednost mora biti broj.")
    elif not math.isfinite(revision.llm_temperature):
        _add_error(errors, "llm_temperature", "Vrijednost mora biti konačan broj.")
    elif revision.llm_temperature < 0:
        _add_error(errors, "llm_temperature", "Vrijednost ne smije biti negativna.")

    for field in ("min_relevance_score", "min_rerank_score", "rerank_score_margin"):
        value = getattr(revision, field)
        if value is not None:
            if not isinstance(value, (int, float)):
                _add_error(errors, field, "Vrijednost mora biti broj.")
            elif not math.isfinite(value):
                _add_error(errors, field, "Vrijednost mora biti konačan broj.")

    if revision.use_reranking:
        if revision.rerank_top_k is None:
            if complete:
                _add_error(errors, "rerank_top_k", "Polje je obavezno kada je ponovno rangiranje uključeno.")
        elif not isinstance(revision.rerank_top_k, int) or isinstance(
            revision.rerank_top_k, bool
        ) or revision.rerank_top_k <= 0:
            _add_error(errors, "rerank_top_k", "Vrijednost mora biti pozitivan cijeli broj.")
        if revision.reranker_model is None:
            if complete:
                _add_error(
                    errors,
                    "reranker_model",
                    "Model za ponovno rangiranje je obavezan kada je ponovno rangiranje uključeno.",
                )
        elif not revision.reranker_model.is_active:
            _add_error(errors, "reranker_model", "Odabrani model nije aktivan.")
        if (
            revision.rerank_top_k is not None
            and revision.retrieval_top_k is not None
            and revision.rerank_top_k > revision.retrieval_top_k
        ):
            _add_error(errors, "rerank_top_k", "Vrijednost ne smije biti veća od broja rezultata pretrage.")
    elif revision.use_rerank_score_margin:
        _add_error(
            errors,
            "use_rerank_score_margin",
            "Margina rezultata zahtijeva uključeno ponovno rangiranje.",
        )

    if revision.use_rerank_score_margin:
        if revision.rerank_score_margin is None:
            if complete:
                _add_error(
                    errors,
                    "rerank_score_margin",
                    "Margina rezultata je obavezna kada je filtriranje po margini uključeno.",
                )
        elif revision.rerank_score_margin < 0:
            _add_error(errors, "rerank_score_margin", "Vrijednost ne smije biti negativna.")

    if not revision.vector_store_implementation:
        if complete:
            _add_error(errors, "vector_store_implementation", "Polje je obavezno.")
    elif not is_supported_vector_store(revision.vector_store_implementation):
        _add_error(
            errors,
            "vector_store_implementation",
            "Ova implementacija vektorske pohrane trenutno nije podržana.",
        )

    if errors:
        raise ValidationError(errors)


def validate_draft_revision(revision: ConfigurationRevision) -> None:
    _validate_revision(revision, complete=False)


def validate_revision(revision: ConfigurationRevision) -> None:
    _validate_revision(revision, complete=True)
