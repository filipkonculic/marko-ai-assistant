import django.db.models.deletion
from django.db import migrations, models


def assign_existing_chunks_to_active_index(apps, schema_editor):
    DocumentChunk = apps.get_model("knowledge", "DocumentChunk")
    Functionality = apps.get_model("runtime_config", "Functionality")
    KnowledgeBaseIndex = apps.get_model("knowledge", "KnowledgeBaseIndex")

    if not DocumentChunk.objects.filter(knowledge_base_index__isnull=True).exists():
        return

    try:
        functionality = Functionality.objects.get(code="chat")
    except Functionality.DoesNotExist as error:
        raise RuntimeError(
            "Knowledge migration requires the 'chat' functionality."
        ) from error
    knowledge_base = functionality.knowledge_base
    index = knowledge_base.active_index
    if index is None:
        raise RuntimeError("Knowledge migration requires an active index.")
    DocumentChunk.objects.filter(knowledge_base_index__isnull=True).update(
        knowledge_base_index_id=index.pk
    )
    index.document_count = knowledge_base.documents.filter(
        is_active=True,
        versions__is_active=True,
    ).distinct().count()
    index.chunk_count = DocumentChunk.objects.filter(
        knowledge_base_index_id=index.pk
    ).count()
    index.save(update_fields=["document_count", "chunk_count"])


class Migration(migrations.Migration):
    dependencies = [
        ("knowledge", "0003_knowledgebase_knowledgebasedocument_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="documentchunk",
            name="knowledge_base_index",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="chunks",
                to="knowledge.knowledgebaseindex",
            ),
        ),
        migrations.RunPython(
            assign_existing_chunks_to_active_index,
            migrations.RunPython.noop,
        ),
        migrations.RemoveConstraint(
            model_name="documentchunk",
            name="unique_chunk_position_per_version",
        ),
        migrations.AddConstraint(
            model_name="documentchunk",
            constraint=models.UniqueConstraint(
                fields=(
                    "knowledge_base_index",
                    "document_version",
                    "position",
                ),
                name="unique_chunk_position_per_index_version",
            ),
        ),
        migrations.AlterField(
            model_name="documentchunk",
            name="knowledge_base_index",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="chunks",
                to="knowledge.knowledgebaseindex",
            ),
        ),
    ]
