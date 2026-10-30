from django.core.management.color import no_style
from django.db import migrations


FUNCTIONALITIES = (
    {
        "id": 1,
        "code": "chat",
        "name": "Pretraga dokumenata",
        "description": (
            "Pretraga i odgovaranje na osnovu dokumenata iz baze znanja."
        ),
        "is_active": True,
        "uses_knowledge_base": True,
    },
    {
        "id": 2,
        "code": "calendar",
        "name": "Kalendar",
        "description": (
            "Kreiranje događaja u korisničkom kalendaru na osnovu zahtjeva "
            "prirodnim jezikom."
        ),
        "is_active": True,
        "uses_knowledge_base": False,
    },
)
SUPPORTED_CODES = tuple(item["code"] for item in FUNCTIONALITIES)


def move_functionality(apps, functionality, target_id):
    Functionality = apps.get_model("runtime_config", "Functionality")
    ConfigurationProfile = apps.get_model(
        "runtime_config",
        "ConfigurationProfile",
    )
    KnowledgeBase = apps.get_model("knowledge", "KnowledgeBase")
    Message = apps.get_model("chat", "Message")

    if functionality.pk == target_id:
        return functionality

    values = {
        field.attname: getattr(functionality, field.attname)
        for field in Functionality._meta.concrete_fields
        if not field.primary_key
    }
    functionality.code = f"legacy-{functionality.pk}-{functionality.code}"
    functionality.save(update_fields=["code"])
    moved = Functionality(id=target_id, **values)
    Functionality.objects.bulk_create([moved])
    Message.objects.filter(functionality_id=functionality.pk).update(
        functionality_id=target_id
    )
    KnowledgeBase.objects.filter(functionality_id=functionality.pk).update(
        functionality_id=target_id
    )
    ConfigurationProfile.objects.filter(functionality_id=functionality.pk).update(
        functionality_id=target_id
    )
    Functionality.objects.filter(pk=functionality.pk).delete()
    return moved


def normalize_supported_functionalities(apps, schema_editor):
    Functionality = apps.get_model("runtime_config", "Functionality")
    KnowledgeBase = apps.get_model("knowledge", "KnowledgeBase")

    KnowledgeBase.objects.exclude(functionality__code="chat").delete()
    Functionality.objects.exclude(code__in=SUPPORTED_CODES).delete()

    for values in FUNCTIONALITIES:
        functionality = Functionality.objects.filter(code=values["code"]).first()
        if functionality is None:
            functionality = Functionality.objects.create(
                id=values["id"],
                code=values["code"],
                name=values["name"],
                description=values["description"],
                is_active=values["is_active"],
                uses_knowledge_base=values["uses_knowledge_base"],
            )
        else:
            functionality = move_functionality(
                apps,
                functionality,
                values["id"],
            )
            Functionality.objects.filter(pk=functionality.pk).update(
                name=values["name"],
                description=values["description"],
                is_active=values["is_active"],
                uses_knowledge_base=values["uses_knowledge_base"],
            )

    chat = Functionality.objects.get(code="chat")
    KnowledgeBase.objects.get_or_create(functionality_id=chat.pk)

    sql_statements = schema_editor.connection.ops.sequence_reset_sql(
        no_style(),
        (Functionality, KnowledgeBase),
    )
    with schema_editor.connection.cursor() as cursor:
        for sql in sql_statements:
            cursor.execute(sql)


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0010_allow_non_knowledge_assistant_messages"),
        ("knowledge", "0013_rename_document_version_is_active_to_is_current"),
        ("runtime_config", "0019_remove_configurationrevision_system_rules_and_more"),
    ]

    operations = [
        migrations.RunPython(
            normalize_supported_functionalities,
        ),
    ]
