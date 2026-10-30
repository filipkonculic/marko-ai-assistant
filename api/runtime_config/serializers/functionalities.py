from rest_framework import serializers

from runtime_config.models import Functionality
from runtime_config.services.functionality_state import resolve_functionality_state


class FunctionalitySerializer(serializers.ModelSerializer):
    active_profile_id = serializers.IntegerField(
        source="active_configuration_id",
        read_only=True,
    )
    active_revision_id = serializers.SerializerMethodField()
    knowledge_base_id = serializers.SerializerMethodField()
    active_index_id = serializers.SerializerMethodField()
    availability = serializers.SerializerMethodField()
    rebuild_status = serializers.SerializerMethodField()
    has_draft = serializers.BooleanField(read_only=True)

    class Meta:
        model = Functionality
        fields = [
            "id",
            "code",
            "name",
            "description",
            "is_active",
            "uses_knowledge_base",
            "availability",
            "rebuild_status",
            "active_profile_id",
            "active_revision_id",
            "knowledge_base_id",
            "active_index_id",
            "has_draft",
        ]
        read_only_fields = fields

    def get_active_revision_id(self, functionality):
        profile = functionality.active_configuration
        return profile.current_revision_id if profile else None

    def get_knowledge_base_id(self, functionality):
        knowledge_base = getattr(functionality, "knowledge_base", None)
        return knowledge_base.pk if knowledge_base else None

    def get_active_index_id(self, functionality):
        knowledge_base = getattr(functionality, "knowledge_base", None)
        return knowledge_base.active_index_id if knowledge_base else None

    def get_availability(self, functionality):
        return resolve_functionality_state(functionality).availability

    def get_rebuild_status(self, functionality):
        return resolve_functionality_state(functionality).rebuild_status
