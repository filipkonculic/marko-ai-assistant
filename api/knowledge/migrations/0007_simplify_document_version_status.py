from django.db import migrations, models


def normalize_document_version_statuses(apps, schema_editor):
    DocumentVersion = apps.get_model("knowledge", "DocumentVersion")
    DocumentVersion.objects.filter(status__in=["pending", "ready"]).update(
        status="idle"
    )


def restore_document_version_statuses(apps, schema_editor):
    DocumentVersion = apps.get_model("knowledge", "DocumentVersion")
    DocumentVersion.objects.filter(status="idle", is_active=True).update(
        status="ready"
    )
    DocumentVersion.objects.filter(status="idle", is_active=False).update(
        status="pending"
    )


class Migration(migrations.Migration):
    dependencies = [
        ("knowledge", "0006_alter_knowledgebasedocument_options"),
    ]

    operations = [
        migrations.RunPython(
            normalize_document_version_statuses,
            restore_document_version_statuses,
        ),
        migrations.AlterField(
            model_name="documentversion",
            name="status",
            field=models.CharField(
                choices=[
                    ("idle", "Idle"),
                    ("processing", "Processing"),
                    ("failed", "Failed"),
                ],
                default="idle",
                max_length=16,
            ),
        ),
    ]
