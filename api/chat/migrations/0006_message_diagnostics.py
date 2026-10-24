import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0005_messagefeedback"),
        ("knowledge", "0012_chunkembedding"),
        ("runtime_config", "0015_seed_serbian_rag_models"),
    ]

    operations = [
        migrations.AddField(
            model_name="message",
            name="configuration_revision",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="messages",
                to="runtime_config.configurationrevision",
            ),
        ),
        migrations.AddField(
            model_name="message",
            name="fallback_reason",
            field=models.CharField(
                blank=True,
                choices=[
                    ("no_retrieval_results", "No retrieval results"),
                    ("no_rerank_results", "No rerank results"),
                    ("model_fallback", "Model fallback"),
                ],
                max_length=32,
            ),
        ),
        migrations.AddField(
            model_name="message",
            name="knowledge_base_index",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="messages",
                to="knowledge.knowledgebaseindex",
            ),
        ),
        migrations.AddField(
            model_name="messagesource",
            name="embedding_score",
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="messagesource",
            name="rerank_score",
            field=models.FloatField(blank=True, null=True),
        ),
    ]
