from django.db import migrations


EMBEDDING_MODELS = (
    {
        "model_id": "sentence-transformers/all-MiniLM-L6-v2",
        "display_name": "All MiniLM L6 v2",
        "description": "Fast general-purpose English sentence embedding model.",
        "is_recommended": False,
        "metadata": {"languages": ["en"], "dimensions": 384},
    },
    {
        "model_id": "sentence-transformers/all-mpnet-base-v2",
        "display_name": "All MPNet Base v2",
        "description": "General-purpose English model focused on embedding quality.",
        "is_recommended": False,
        "metadata": {"languages": ["en"], "dimensions": 768},
    },
    {
        "model_id": "sentence-transformers/multi-qa-MiniLM-L6-cos-v1",
        "display_name": "Multi-QA MiniLM L6 Cosine v1",
        "description": "Efficient embedding model trained for semantic search.",
        "is_recommended": False,
        "metadata": {"languages": ["en"], "dimensions": 384},
    },
    {
        "model_id": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        "display_name": "Multilingual MiniLM L12 v2",
        "description": "Multilingual sentence embedding model supporting 50+ languages.",
        "is_recommended": True,
        "metadata": {"languages": ["multilingual"], "dimensions": 384},
    },
)


RERANKER_MODELS = (
    {
        "model_id": "cross-encoder/ms-marco-MiniLM-L-6-v2",
        "display_name": "MS MARCO MiniLM L6 v2",
        "description": "Cross-encoder trained for passage reranking.",
        "is_recommended": True,
        "metadata": {"languages": ["en"], "task": "reranking"},
    },
    {
        "model_id": "amberoad/bert-multilingual-passage-reranking-msmarco",
        "display_name": "Multilingual BERT Passage Reranker",
        "description": "Multilingual passage reranker trained on MS MARCO.",
        "is_recommended": False,
        "metadata": {"languages": ["multilingual"], "task": "reranking"},
    },
)


def seed_catalogs(apps, schema_editor):
    EmbeddingModel = apps.get_model("runtime_config", "EmbeddingModel")
    RerankerModel = apps.get_model("runtime_config", "RerankerModel")
    for values in EMBEDDING_MODELS:
        model_id = values["model_id"]
        defaults = {key: value for key, value in values.items() if key != "model_id"}
        EmbeddingModel.objects.get_or_create(model_id=model_id, defaults=defaults)
    for values in RERANKER_MODELS:
        model_id = values["model_id"]
        defaults = {key: value for key, value in values.items() if key != "model_id"}
        RerankerModel.objects.get_or_create(model_id=model_id, defaults=defaults)


class Migration(migrations.Migration):
    dependencies = [
        (
            "runtime_config",
            "0002_configurationrevision_unique_draft_revision_per_configuration",
        )
    ]

    operations = [
        migrations.RunPython(seed_catalogs, migrations.RunPython.noop),
    ]
