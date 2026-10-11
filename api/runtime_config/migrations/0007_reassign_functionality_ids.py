from django.db import migrations


FORWARD_IDS = {
    "chat": 1,
    "email": 2,
    "calendar": 3,
    "jira": 4,
    "slack": 5,
}

REVERSE_IDS = {
    "chat": 1,
    "email": 5,
    "calendar": 6,
    "jira": 7,
    "slack": 8,
}


def _move_functionality(apps, functionality, target_id, code):
    Functionality = apps.get_model("runtime_config", "Functionality")
    Message = apps.get_model("chat", "Message")
    KnowledgeBase = apps.get_model("knowledge", "KnowledgeBase")
    ConfigurationProfile = apps.get_model("runtime_config", "ConfigurationProfile")

    source_id = functionality.pk
    if source_id == target_id:
        return functionality

    values = {
        field.attname: getattr(functionality, field.attname)
        for field in Functionality._meta.concrete_fields
        if not field.primary_key
    }
    values["code"] = code
    moved = Functionality(id=target_id, **values)
    Functionality.objects.bulk_create([moved])

    Message.objects.filter(functionality_id=source_id).update(functionality_id=target_id)
    KnowledgeBase.objects.filter(functionality_id=source_id).update(functionality_id=target_id)
    ConfigurationProfile.objects.filter(functionality_id=source_id).update(
        functionality_id=target_id
    )
    Functionality.objects.filter(pk=source_id).delete()
    return moved


def _reassign_ids(apps, target_ids, move_order):
    Functionality = apps.get_model("runtime_config", "Functionality")
    functionalities = {
        functionality.code: functionality
        for functionality in Functionality.objects.filter(code__in=target_ids)
    }

    for code, functionality in functionalities.items():
        functionality.code = f"legacy-{functionality.pk}-{code}"
        functionality.save(update_fields=["code"])

    for code in move_order:
        functionality = functionalities.get(code)
        if functionality is None:
            continue
        moved = _move_functionality(apps, functionality, target_ids[code], code)
        moved.code = code
        moved.save(update_fields=["code"])


def reassign_functionality_ids(apps, schema_editor):
    _reassign_ids(
        apps,
        FORWARD_IDS,
        ("chat", "email", "calendar", "jira", "slack"),
    )


def restore_functionality_ids(apps, schema_editor):
    _reassign_ids(
        apps,
        REVERSE_IDS,
        ("slack", "jira", "calendar", "email", "chat"),
    )


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0003_message_functionality"),
        ("knowledge", "0006_alter_knowledgebasedocument_options"),
        ("runtime_config", "0006_functionality_display_order"),
    ]

    operations = [
        migrations.RunPython(reassign_functionality_ids, restore_functionality_ids),
    ]
