from rest_framework import serializers

from runtime_config.models import ConfigurationProfile


class ConfigurationProfileSerializer(serializers.ModelSerializer):
    functionality_code = serializers.CharField(
        source="functionality.code",
        read_only=True,
    )

    class Meta:
        model = ConfigurationProfile
        fields = [
            "id",
            "functionality_code",
            "name",
            "description",
            "is_active",
            "current_revision_id",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "functionality_code",
            "is_active",
            "current_revision_id",
            "created_at",
            "updated_at",
        ]
