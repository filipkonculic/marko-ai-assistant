from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Application user using Django's built-in authentication behavior."""

    email = models.EmailField("email address", unique=True)
    first_name = models.CharField("first name", max_length=150)
    last_name = models.CharField("last name", max_length=150)
