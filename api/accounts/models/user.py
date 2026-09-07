from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Application user using Django's built-in authentication behavior."""
