from django.db import models


class ConfigurationProfile(models.Model):
    functionality = models.ForeignKey(
        "runtime_config.Functionality",
        on_delete=models.CASCADE,
        related_name="configurations",
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    current_revision = models.ForeignKey(
        "runtime_config.ConfigurationRevision",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="current_for_configurations",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["functionality", "name"],
                name="unique_configuration_name_per_functionality",
            )
        ]

    def __str__(self) -> str:
        return self.name
