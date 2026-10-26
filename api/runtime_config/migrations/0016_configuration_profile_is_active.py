from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("runtime_config", "0015_seed_serbian_rag_models"),
    ]

    operations = [
        migrations.AddField(
            model_name="configurationprofile",
            name="is_active",
            field=models.BooleanField(default=True),
        ),
    ]
