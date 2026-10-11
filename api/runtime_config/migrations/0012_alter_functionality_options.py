from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("runtime_config", "0011_create_empty_drafts_for_profiles_without_revisions"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="functionality",
            options={"ordering": ["id"]},
        ),
    ]
