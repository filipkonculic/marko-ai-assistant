from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("knowledge", "0009_alter_knowledgebase_options_and_more"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="knowledgebaseindex",
            name="storage_metadata",
        ),
    ]
