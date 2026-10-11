from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("knowledge", "0005_knowledgebaseindex_unique_processing_index_per_knowledge_base"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="knowledgebasedocument",
            options={
                "ordering": [
                    "knowledge_base_id",
                    "document__title",
                    "document_id",
                ],
            },
        ),
    ]
