from django.db import models


class ModelCatalogEntry(models.Model):
    model_id = models.CharField(max_length=255, unique=True)
    display_name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True
        ordering = ["display_name", "id"]

    def __str__(self) -> str:
        return self.display_name

