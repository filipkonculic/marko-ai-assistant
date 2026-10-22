import django.db.models.deletion
import pgvector.django.vector
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("knowledge", "0011_remove_knowledgebaseindex_started_at"),
        ("vector", "0001_enable_vector_extension"),
    ]

    operations = [
        migrations.CreateModel(
            name="ChunkEmbedding",
            fields=[
                (
                    "chunk",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        primary_key=True,
                        related_name="embedding",
                        serialize=False,
                        to="knowledge.documentchunk",
                    ),
                ),
                ("vector", pgvector.django.vector.VectorField()),
            ],
        ),
    ]
