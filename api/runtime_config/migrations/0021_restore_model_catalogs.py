from django.db import migrations


EMBEDDING_MODELS = (
    (
        "sentence-transformers/all-MiniLM-L6-v2",
        "All MiniLM L6 v2",
        "Fast general-purpose English sentence embedding model.",
    ),
    (
        "sentence-transformers/all-mpnet-base-v2",
        "All MPNet Base v2",
        "General-purpose English model focused on embedding quality.",
    ),
    (
        "sentence-transformers/multi-qa-MiniLM-L6-cos-v1",
        "Multi-QA MiniLM L6 Cosine v1",
        "Efficient embedding model trained for semantic search.",
    ),
    (
        "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        "Multilingual MiniLM L12 v2",
        "Multilingual sentence embedding model supporting 50+ languages.",
    ),
    (
        "intfloat/multilingual-e5-small",
        "Multilingual E5 Small",
        "Multilingual embedding model trained for text retrieval.",
    ),
)

RERANKER_MODELS = (
    (
        "cross-encoder/ms-marco-MiniLM-L-6-v2",
        "MS MARCO MiniLM L6 v2",
        "Cross-encoder trained for passage reranking.",
    ),
    (
        "amberoad/bert-multilingual-passage-reranking-msmarco",
        "Multilingual BERT Passage Reranker",
        "Multilingual passage reranker trained on MS MARCO.",
    ),
    (
        "unicamp-dl/mMiniLM-L6-v2-mmarco-v2",
        "Multilingual mMARCO MiniLM L6 v2",
        "Multilingual MiniLM cross-encoder trained for passage reranking.",
    ),
)


def restore_model_catalogs(apps, schema_editor):
    EmbeddingModel = apps.get_model("runtime_config", "EmbeddingModel")
    RerankerModel = apps.get_model("runtime_config", "RerankerModel")

    for model_id, display_name, description in EMBEDDING_MODELS:
        EmbeddingModel.objects.update_or_create(
            model_id=model_id,
            defaults={
                "display_name": display_name,
                "description": description,
            },
        )
    for model_id, display_name, description in RERANKER_MODELS:
        RerankerModel.objects.update_or_create(
            model_id=model_id,
            defaults={
                "display_name": display_name,
                "description": description,
            },
        )


class Migration(migrations.Migration):
    dependencies = [
        ("runtime_config", "0020_normalize_supported_functionalities"),
    ]

    operations = [
        migrations.RunPython(
            restore_model_catalogs,
            migrations.RunPython.noop,
        ),
    ]
