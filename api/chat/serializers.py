from rest_framework import serializers

from chat.models import Conversation, Message, MessageSource


class MessageSourceSerializer(serializers.ModelSerializer):
    chunk_id = serializers.UUIDField(source="document_chunk_id", read_only=True)
    document_id = serializers.IntegerField(
        source="document_chunk.document_version.document_id",
        read_only=True,
    )
    document_version_id = serializers.IntegerField(
        source="document_chunk.document_version_id",
        read_only=True,
    )
    version_number = serializers.IntegerField(
        source="document_chunk.document_version.version_number",
        read_only=True,
    )
    document_title = serializers.CharField(
        source="document_chunk.document_version.document.title",
        read_only=True,
    )
    original_filename = serializers.CharField(
        source="document_chunk.document_version.original_filename",
        read_only=True,
    )
    section_title = serializers.CharField(
        source="document_chunk.section_title",
        read_only=True,
    )
    text = serializers.CharField(source="document_chunk.text", read_only=True)

    class Meta:
        model = MessageSource
        fields = [
            "position",
            "chunk_id",
            "document_id",
            "document_version_id",
            "version_number",
            "document_title",
            "original_filename",
            "section_title",
            "text",
        ]
        read_only_fields = fields


class MessageSerializer(serializers.ModelSerializer):
    sources = MessageSourceSerializer(many=True, read_only=True)

    class Meta:
        model = Message
        fields = [
            "id",
            "role",
            "content",
            "sequence_number",
            "status",
            "error_code",
            "sources",
            "created_at",
            "completed_at",
        ]
        read_only_fields = fields


class ConversationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = ["id", "title", "icon", "icon_color", "created_at", "updated_at"]
        read_only_fields = fields


class ConversationDetailSerializer(ConversationSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta(ConversationSerializer.Meta):
        fields = [*ConversationSerializer.Meta.fields, "messages"]


class MessageCreateSerializer(serializers.Serializer):
    content = serializers.CharField(max_length=8000, trim_whitespace=True)
