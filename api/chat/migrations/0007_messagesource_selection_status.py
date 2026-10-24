from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0006_message_diagnostics"),
    ]

    operations = [
        migrations.AddField(
            model_name="messagesource",
            name="selection_status",
            field=models.CharField(
                choices=[
                    ("used", "Used in context"),
                    ("below_rerank_threshold", "Below rerank threshold"),
                    ("outside_rerank_limit", "Outside rerank limit"),
                    ("outside_score_margin", "Outside score margin"),
                ],
                default="used",
                max_length=32,
            ),
        ),
    ]
