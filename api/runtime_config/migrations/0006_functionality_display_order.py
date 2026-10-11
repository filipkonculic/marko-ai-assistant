from django.db import migrations, models


DISPLAY_ORDER = {
    "chat": 0,
    "email": 1,
    "calendar": 2,
    "jira": 3,
    "slack": 4,
}


def set_functionality_display_order(apps, schema_editor):
    Functionality = apps.get_model("runtime_config", "Functionality")
    for code, display_order in DISPLAY_ORDER.items():
        Functionality.objects.filter(code=code).update(display_order=display_order)


class Migration(migrations.Migration):
    dependencies = [
        ("runtime_config", "0005_seed_chat_source_functionalities"),
    ]

    operations = [
        migrations.AddField(
            model_name="functionality",
            name="display_order",
            field=models.PositiveSmallIntegerField(default=0),
        ),
        migrations.RunPython(set_functionality_display_order, migrations.RunPython.noop),
        migrations.AlterModelOptions(
            name="functionality",
            options={"ordering": ["display_order", "id"]},
        ),
    ]
