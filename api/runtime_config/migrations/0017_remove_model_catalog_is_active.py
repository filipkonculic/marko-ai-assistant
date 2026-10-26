from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("runtime_config", "0016_configuration_profile_is_active"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="embeddingmodel",
            name="is_active",
        ),
        migrations.RemoveField(
            model_name="rerankermodel",
            name="is_active",
        ),
    ]
