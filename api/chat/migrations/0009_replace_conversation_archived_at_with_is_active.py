from django.db import migrations, models
from django.utils import timezone


def copy_archive_state(apps, schema_editor):
    Conversation = apps.get_model("chat", "Conversation")
    Conversation.objects.filter(archived_at__isnull=False).update(is_active=False)


def restore_archive_state(apps, schema_editor):
    Conversation = apps.get_model("chat", "Conversation")
    Conversation.objects.filter(is_active=False).update(archived_at=timezone.now())


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0008_alter_messagesource_embedding_score_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="conversation",
            name="is_active",
            field=models.BooleanField(default=True),
        ),
        migrations.RunPython(copy_archive_state, restore_archive_state),
        migrations.RemoveField(
            model_name="conversation",
            name="archived_at",
        ),
    ]
