from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("knowledge", "0010_remove_knowledgebaseindex_storage_metadata"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="knowledgebaseindex",
            name="started_at",
        ),
    ]
