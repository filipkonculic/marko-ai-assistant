from django.db import migrations


def create_empty_drafts(apps, schema_editor):
    ConfigurationProfile = apps.get_model("runtime_config", "ConfigurationProfile")
    ConfigurationRevision = apps.get_model("runtime_config", "ConfigurationRevision")

    profiles = ConfigurationProfile.objects.filter(revisions__isnull=True)
    ConfigurationRevision.objects.bulk_create(
        [
            ConfigurationRevision(
                configuration=profile,
                version=1,
                status="draft",
            )
            for profile in profiles
        ]
    )


class Migration(migrations.Migration):
    dependencies = [
        ("runtime_config", "0010_alter_configurationrevision_chunk_size_and_more"),
    ]

    operations = [migrations.RunPython(create_empty_drafts, migrations.RunPython.noop)]
