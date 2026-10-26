from django.contrib.auth.models import Group
from rest_framework import serializers

from knowledge.models import Document, DocumentVersion, KnowledgeBaseDocument


class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ["id", "name"]
        read_only_fields = fields


class DocumentSerializer(serializers.ModelSerializer):
    current_version_id = serializers.SerializerMethodField()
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
            "current_version_id",
            "allowed_groups",
            "allowed_group_ids",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_active", "created_at", "updated_at"]

    def get_current_version_id(self, document):
        current_version = next(
            (version for version in document.versions.all() if version.is_current),
            None,
        )
        return current_version.pk if current_version else None


class DocumentVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentVersion
        fields = [
            "id",
            "document_id",
            "version_number",
            "original_filename",
            "is_current",
            "created_at",
        ]
        read_only_fields = fields


class DocumentVersionUploadSerializer(serializers.Serializer):
    file = serializers.FileField(write_only=True)


class DocumentMembershipBulkSerializer(serializers.Serializer):
    document_ids = serializers.PrimaryKeyRelatedField(
        source="documents",
        queryset=Document.objects.filter(is_active=True),
        many=True,
        allow_empty=False,
        error_messages={
            "required": "Odaberite najmanje jedan dokument.",
            "empty": "Odaberite najmanje jedan dokument.",
        },
    )
    functionality_code = serializers.SlugField(
        max_length=100,
        error_messages={"required": "Funkcionalnost je obavezna."},
    )

    def validate_document_ids(self, documents):
        if len({document.pk for document in documents}) != len(documents):
            raise serializers.ValidationError("Dokumenti se ne smiju ponavljati.")
        return documents


class DocumentMembershipSerializer(serializers.ModelSerializer):
    document = DocumentSerializer(read_only=True)
    functionality_code = serializers.CharField(
        source="knowledge_base.functionality.code",
        read_only=True,
    )
    knowledge_base_name = serializers.CharField(
        source="knowledge_base.functionality.name",
        read_only=True,
    )
    added_by_username = serializers.CharField(
        source="added_by.username",
        read_only=True,
    )

    class Meta:
        model = KnowledgeBaseDocument
        fields = [
            "id",
            "knowledge_base_id",
            "knowledge_base_name",
            "functionality_code",
            "document_id",
            "document",
            "added_by_username",
            "created_at",
        ]
        read_only_fields = fields
