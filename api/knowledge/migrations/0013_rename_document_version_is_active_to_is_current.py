from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("knowledge", "0012_chunkembedding"),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name="documentversion",
            name="unique_active_version_per_document",
        ),
        migrations.RenameField(
            model_name="documentversion",
            old_name="is_active",
            new_name="is_current",
        ),
        migrations.AddConstraint(
            model_name="documentversion",
            constraint=models.UniqueConstraint(
                condition=models.Q(is_current=True),
                fields=("document",),
                name="unique_current_version_per_document",
            ),
        ),
    ]
