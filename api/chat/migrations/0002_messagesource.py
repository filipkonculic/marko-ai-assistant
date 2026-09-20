import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0001_initial"),
        ("knowledge", "0002_alter_documentversion_file"),
    ]

    operations = [
        migrations.CreateModel(
            name="MessageSource",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("position", models.PositiveIntegerField()),
                (
                    "document_chunk",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="message_sources",
                        to="knowledge.documentchunk",
                    ),
                ),
                (
                    "message",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="sources",
                        to="chat.message",
                    ),
                ),
            ],
            options={
                "ordering": ["message_id", "position"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("message", "document_chunk"),
                        name="unique_message_source_chunk",
                    ),
                    models.UniqueConstraint(
                        fields=("message", "position"),
                        name="unique_message_source_position",
                    ),
                ],
            },
        ),
    ]
