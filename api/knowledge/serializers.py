from django.contrib.auth.models import Group
from rest_framework import serializers

from knowledge.models import Document, DocumentVersion


class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ["id", "name"]
        read_only_fields = fields


class DocumentSerializer(serializers.ModelSerializer):
    allowed_groups = GroupSerializer(many=True, read_only=True)
    allowed_group_ids = serializers.PrimaryKeyRelatedField(
        source="allowed_groups",
        queryset=Group.objects.all(),
        many=True,
        required=False,
        write_only=True,
    )

    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "description",
            "is_active",
            "allowed_groups",
            "allowed_group_ids",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class DocumentVersionSerializer(serializers.ModelSerializer):
    chunk_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = DocumentVersion
        fields = [
            "id",
            "document_id",
            "version_number",
            "original_filename",
            "status",
            "is_active",
            "processing_error",
            "chunk_count",
            "created_at",
            "processed_at",
        ]
        read_only_fields = fields


class DocumentVersionUploadSerializer(serializers.Serializer):
    file = serializers.FileField(write_only=True)
