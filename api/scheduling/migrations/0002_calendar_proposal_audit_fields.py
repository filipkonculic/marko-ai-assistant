from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("scheduling", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="calendareventproposal",
            name="destination_calendar_display_name",
            field=models.CharField(blank=True, max_length=255),
        ),
        migrations.AddField(
            model_name="calendareventproposal",
            name="initial_values",
            field=models.JSONField(default=dict),
        ),
    ]
