from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("knowledge", "0007_simplify_document_version_status"),
    ]

    operations = [
        migrations.RemoveIndex(
            model_name="documentversion",
            name="doc_version_status_idx",
        ),
        migrations.RemoveField(
            model_name="documentversion",
            name="processing_error",
        ),
        migrations.RemoveField(
            model_name="documentversion",
            name="processed_at",
        ),
        migrations.RemoveField(
            model_name="documentversion",
            name="status",
        ),
    ]
