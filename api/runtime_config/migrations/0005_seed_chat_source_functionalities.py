from django.db import migrations


FUNCTIONALITIES = (
    (
        "chat",
        "Pretraga dokumenata",
        "Pretraga i odgovaranje na osnovu dokumenata iz baze znanja.",
        True,
    ),
    ("email", "Email", "Pretraga i korištenje sadržaja iz email poruka.", False),
    ("calendar", "Kalendar", "Pretraga događaja i informacija iz kalendara.", False),
    ("jira", "Jira", "Pretraga zadataka i projektnih informacija iz Jire.", False),
    ("slack", "Slack", "Pretraga poruka i sadržaja iz Slacka.", False),
)


def seed_functionalities(apps, schema_editor):
    Functionality = apps.get_model("runtime_config", "Functionality")
    KnowledgeBase = apps.get_model("knowledge", "KnowledgeBase")

    for code, name, description, is_active in FUNCTIONALITIES:
        functionality, _ = Functionality.objects.get_or_create(
            code=code,
            defaults={
                "name": name,
                "description": description,
                "is_active": is_active,
            },
        )
        KnowledgeBase.objects.get_or_create(
            functionality=functionality,
            defaults={"name": f"{name} baza znanja"},
        )


class Migration(migrations.Migration):
    dependencies = [
        ("knowledge", "0005_knowledgebaseindex_unique_processing_index_per_knowledge_base"),
        ("runtime_config", "0004_configurationrevision_activation_audit"),
    ]

    operations = [
        migrations.RunPython(seed_functionalities, migrations.RunPython.noop),
    ]
