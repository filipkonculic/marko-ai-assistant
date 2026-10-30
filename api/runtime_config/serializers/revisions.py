from rest_framework import serializers

from runtime_config.models import (
    ConfigurationRevision,
    KnowledgeBaseRevisionSettings,
    LLMEndpoint,
)
from runtime_config.revision_fields import (
    COMMON_REVISION_EDITABLE_FIELDS,
    KNOWLEDGE_REVISION_EDITABLE_FIELDS,
)


class KnowledgeBaseRevisionSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = KnowledgeBaseRevisionSettings
        fields = KNOWLEDGE_REVISION_EDITABLE_FIELDS


class ConfigurationRevisionSerializer(serializers.ModelSerializer):
    profile_id = serializers.IntegerField(
        source="configuration_id",
        read_only=True,
    )
    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True,
    )
    activated_by_username = serializers.CharField(
        source="activated_by.username",
        read_only=True,
    )
    llm_endpoint_name = serializers.CharField(
        source="llm_endpoint.name",
        read_only=True,
    )
    knowledge_settings = serializers.SerializerMethodField()

    def get_knowledge_settings(self, revision):
        settings = getattr(revision, "knowledge_settings", None)
        if settings is None:
            return None
        return KnowledgeBaseRevisionSettingsSerializer(settings).data

    class Meta:
        model = ConfigurationRevision
        fields = [
            "id",
            "profile_id",
            "version",
            "status",
            "based_on_id",
            *COMMON_REVISION_EDITABLE_FIELDS,
            "knowledge_settings",
            "llm_endpoint_name",
            "created_by_username",
            "activated_by_username",
            "activated_at",
            "activation_error",
            "created_at",
        ]
        read_only_fields = fields


class ConfigurationRevisionWriteSerializer(serializers.ModelSerializer):
    llm_endpoint = serializers.PrimaryKeyRelatedField(
        queryset=LLMEndpoint.objects.filter(is_active=True),
        allow_null=True,
        required=False,
    )
    knowledge_settings = KnowledgeBaseRevisionSettingsSerializer(required=False)

    class Meta:
        model = ConfigurationRevision
        fields = [
            *COMMON_REVISION_EDITABLE_FIELDS,
            "knowledge_settings",
        ]
