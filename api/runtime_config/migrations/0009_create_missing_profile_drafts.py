from django.db import migrations


REVISION_FIELDS = (
    "system_rules",
    "fallback_answer",
    "llm_endpoint_id",
    "llm_model_name",
    "llm_temperature",
    "llm_max_tokens",
    "llm_timeout_seconds",
    "retrieval_top_k",
    "min_relevance_score",
    "use_reranking",
    "reranker_model_id",
    "rerank_top_k",
    "min_rerank_score",
    "use_rerank_score_margin",
    "rerank_score_margin",
    "embedding_model_id",
    "chunk_size",
    "vector_store_implementation",
    "extensions",
)


def create_missing_profile_drafts(apps, schema_editor):
    ConfigurationProfile = apps.get_model("runtime_config", "ConfigurationProfile")
    ConfigurationRevision = apps.get_model("runtime_config", "ConfigurationRevision")

    profiles = ConfigurationProfile.objects.filter(revisions__isnull=True).select_related(
        "functionality__active_configuration__current_revision"
    )
    for profile in profiles:
        active_configuration = profile.functionality.active_configuration
        source = active_configuration.current_revision if active_configuration else None
        if source is None:
            continue
        values = {field: getattr(source, field) for field in REVISION_FIELDS}
        values["extensions"] = dict(values["extensions"])
        ConfigurationRevision.objects.create(
            configuration=profile,
            version=1,
            status="draft",
            **values,
        )


class Migration(migrations.Migration):
    dependencies = [("runtime_config", "0008_remove_functionality_display_order")]

    operations = [migrations.RunPython(create_missing_profile_drafts, migrations.RunPython.noop)]
