from rest_framework import serializers

from runtime_config.models import EmbeddingModel, LLMEndpoint, RerankerModel


class LLMEndpointSerializer(serializers.ModelSerializer):
    api_key = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
        trim_whitespace=False,
        style={"input_type": "password"},
    )
    has_api_key = serializers.SerializerMethodField()

    class Meta:
        model = LLMEndpoint
        fields = [
            "id",
            "name",
            "base_url",
            "api_key",
            "has_api_key",
            "is_active",
            "last_check_status",
            "last_checked_at",
            "last_check_error",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "last_check_status",
            "last_checked_at",
            "last_check_error",
            "created_at",
            "updated_at",
        ]

    def validate_base_url(self, value):
        normalized = value.rstrip("/")
        for suffix in ("/chat/completions", "/models"):
            if normalized.endswith(suffix):
                normalized = normalized[: -len(suffix)]
        return normalized

    def get_has_api_key(self, endpoint):
        return bool(endpoint.encrypted_api_key)


class ModelCatalogSerializer(serializers.ModelSerializer):
    class Meta:
        fields = [
            "id",
            "model_id",
            "display_name",
            "description",
            "is_active",
        ]
        read_only_fields = fields


class EmbeddingModelSerializer(ModelCatalogSerializer):
    class Meta(ModelCatalogSerializer.Meta):
        model = EmbeddingModel


class RerankerModelSerializer(ModelCatalogSerializer):
    class Meta(ModelCatalogSerializer.Meta):
        model = RerankerModel
