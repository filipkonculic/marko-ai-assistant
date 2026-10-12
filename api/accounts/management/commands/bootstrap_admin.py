import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create the initial administrator from environment variables."

    def handle(self, *args, **options):
        names = {
            "username": "DJANGO_SUPERUSER_USERNAME",
            "email": "DJANGO_SUPERUSER_EMAIL",
            "password": "DJANGO_SUPERUSER_PASSWORD",
            "first_name": "DJANGO_SUPERUSER_FIRST_NAME",
            "last_name": "DJANGO_SUPERUSER_LAST_NAME",
        }
        values = {
            field: os.environ.get(variable, "").strip()
            for field, variable in names.items()
        }
        if not any(values.values()):
            self.stdout.write(
                "Initial administrator configuration not provided; skipping."
            )
            return

        missing = [names[field] for field, value in values.items() if not value]
        if missing:
            raise CommandError(
                "Missing initial administrator configuration: " + ", ".join(missing)
            )

        user_model = get_user_model()
        if user_model.objects.filter(username=values["username"]).exists():
            self.stdout.write("Initial administrator already exists.")
            return

        user_model.objects.create_superuser(**values)
        self.stdout.write(self.style.SUCCESS("Initial administrator created."))
