from django.db import models


class Functionality(models.Model):
    code = models.SlugField(max_length=100, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    uses_knowledge_base = models.BooleanField(default=False)
    active_configuration = models.ForeignKey(
        "runtime_config.ConfigurationProfile",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="active_for_functionalities",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return self.name
