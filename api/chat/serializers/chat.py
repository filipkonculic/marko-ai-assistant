from rest_framework import serializers

from chat.functionality_results import serialize_message_result
from chat.models import Conversation, Message, MessageFeedback, MessageSource
from runtime_config.models import Functionality


class ChatFunctionalitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Functionality
        fields = ["code", "name"]
        read_only_fields = fields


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
    sources = serializers.SerializerMethodField()
    rating = serializers.SerializerMethodField()
    functionality_code = serializers.CharField(
        source="functionality.code",
        read_only=True,
    )
    calendar_proposal = serializers.SerializerMethodField()

    def get_calendar_proposal(self, message):
        return serialize_message_result(message)

    def get_rating(self, message):
        feedback_entries = getattr(message, "current_user_feedback", [])
        return feedback_entries[0].rating if feedback_entries else None

    def get_sources(self, message):
        if message.fallback_reason:
            return []
        sources = [
            source
            for source in message.sources.all()
            if source.selection_status == MessageSource.SelectionStatus.USED
        ]
        return MessageSourceSerializer(sources, many=True).data

    class Meta:
        model = Message
        fields = [
            "id",
            "functionality_code",
            "role",
            "content",
            "sequence_number",
            "status",
            "error_code",
            "rating",
            "sources",
            "calendar_proposal",
            "created_at",
            "completed_at",
        ]
        read_only_fields = fields


class ConversationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = [
            "id",
            "title",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class ConversationDetailSerializer(ConversationSerializer):
    messages = MessageSerializer(many=True, read_only=True)
    can_interact = serializers.BooleanField(read_only=True)

    class Meta(ConversationSerializer.Meta):
        fields = [*ConversationSerializer.Meta.fields, "can_interact", "messages"]


class ConversationTitleSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255, trim_whitespace=True)


class MessageCreateSerializer(serializers.Serializer):
    content = serializers.CharField(max_length=8000, trim_whitespace=True)
    functionality_code = serializers.SlugField(max_length=100)


class MessageFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = MessageFeedback
        fields = ["rating", "created_at", "updated_at"]
        read_only_fields = ["created_at", "updated_at"]
