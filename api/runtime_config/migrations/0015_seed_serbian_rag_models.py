from django.db import migrations


EMBEDDING_MODEL = {
    "model_id": "intfloat/multilingual-e5-small",
    "display_name": "Multilingual E5 Small",
    "description": "Multilingual embedding model trained for text retrieval.",
    "is_active": True,
}

RERANKER_MODEL = {
    "model_id": "unicamp-dl/mMiniLM-L6-v2-mmarco-v2",
    "display_name": "Multilingual mMARCO MiniLM L6 v2",
    "description": "Multilingual MiniLM cross-encoder trained for passage reranking.",
    "is_active": True,
}


def seed_models(apps, schema_editor):
    EmbeddingModel = apps.get_model("runtime_config", "EmbeddingModel")
    RerankerModel = apps.get_model("runtime_config", "RerankerModel")

    embedding_id = EMBEDDING_MODEL["model_id"]
    EmbeddingModel.objects.update_or_create(
        model_id=embedding_id,
        defaults={
            key: value
            for key, value in EMBEDDING_MODEL.items()
            if key != "model_id"
        },
    )

    reranker_id = RERANKER_MODEL["model_id"]
    RerankerModel.objects.update_or_create(
        model_id=reranker_id,
        defaults={
            key: value
            for key, value in RERANKER_MODEL.items()
            if key != "model_id"
        },
    )


class Migration(migrations.Migration):
    dependencies = [("runtime_config", "0014_remove_functionality_rag_status")]

    operations = [migrations.RunPython(seed_models, migrations.RunPython.noop)]
