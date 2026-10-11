import django.db.models.deletion
from django.db import migrations, models


def assign_existing_messages_to_chat(apps, schema_editor):
    Message = apps.get_model("chat", "Message")
    Functionality = apps.get_model("runtime_config", "Functionality")

    unassigned = Message.objects.filter(functionality__isnull=True)
    if not unassigned.exists():
        return
    try:
        functionality = Functionality.objects.get(code="chat")
    except Functionality.DoesNotExist as error:
        raise RuntimeError(
            "Existing messages require the 'chat' functionality."
        ) from error
    unassigned.update(functionality=functionality)


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0002_messagesource"),
        ("runtime_config", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="message",
            name="functionality",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="messages",
                to="runtime_config.functionality",
            ),
        ),
        migrations.RunPython(
            assign_existing_messages_to_chat,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="message",
            name="functionality",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="messages",
                to="runtime_config.functionality",
            ),
        ),
    ]
