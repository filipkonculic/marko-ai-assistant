from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("runtime_config", "0007_reassign_functionality_ids"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="functionality",
            name="display_order",
        ),
        migrations.AlterModelOptions(
            name="functionality",
            options={},
        ),
    ]
