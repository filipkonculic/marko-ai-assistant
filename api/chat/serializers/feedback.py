from rest_framework import serializers

from accounts.models import User
from chat.functionality_results import serialize_message_result
from chat.models import MessageFeedback, MessageSource
from knowledge.models import KnowledgeBaseIndex
from runtime_config.models import ConfigurationRevision, Functionality


class FeedbackUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "is_active"]
        read_only_fields = fields


class FeedbackFunctionalitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Functionality
        fields = ["name", "uses_knowledge_base"]
        read_only_fields = fields


class FeedbackConfigurationSummarySerializer(serializers.ModelSerializer):
    profile_id = serializers.IntegerField(source="configuration_id", read_only=True)
    profile_name = serializers.CharField(source="configuration.name", read_only=True)
    functionality_code = serializers.CharField(
        source="configuration.functionality.code",
        read_only=True,
    )
    profile_is_active = serializers.BooleanField(
        source="configuration.is_active",
        read_only=True,
    )

    class Meta:
        model = ConfigurationRevision
        fields = [
            "id",
            "version",
            "profile_id",
            "profile_name",
            "profile_is_active",
            "functionality_code",
        ]
        read_only_fields = fields


class FeedbackIndexSerializer(serializers.ModelSerializer):
    class Meta:
        model = KnowledgeBaseIndex
        fields = ["id"]
        read_only_fields = fields


class FeedbackSourceSerializer(serializers.ModelSerializer):
    chunk_id = serializers.UUIDField(source="document_chunk_id", read_only=True)
    chunk_position = serializers.IntegerField(
        source="document_chunk.position",
        read_only=True,
    )
    section_title = serializers.CharField(
        source="document_chunk.section_title",
        read_only=True,
    )
    text = serializers.CharField(source="document_chunk.text", read_only=True)
    document_id = serializers.IntegerField(
        source="document_chunk.document_version.document_id",
        read_only=True,
    )
    document_title = serializers.CharField(
        source="document_chunk.document_version.document.title",
        read_only=True,
    )
    version_number = serializers.IntegerField(
        source="document_chunk.document_version.version_number",
        read_only=True,
    )

    class Meta:
        model = MessageSource
        fields = [
            "chunk_id",
            "chunk_position",
            "section_title",
            "text",
            "embedding_score",
            "rerank_score",
            "selection_status",
            "document_id",
            "document_title",
            "version_number",
        ]
        read_only_fields = fields


class FeedbackListSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    question = serializers.CharField(source="question_content", read_only=True)
    functionality_name = serializers.CharField(
        source="message.functionality.name",
        read_only=True,
    )

    class Meta:
        model = MessageFeedback
        fields = [
            "id",
            "rating",
            "username",
            "question",
            "functionality_name",
            "created_at",
        ]
        read_only_fields = fields


class FeedbackDetailSerializer(serializers.ModelSerializer):
    user = FeedbackUserSerializer(read_only=True)
    functionality = FeedbackFunctionalitySerializer(
        source="message.functionality",
        read_only=True,
    )
    configuration = FeedbackConfigurationSummarySerializer(
        source="message.configuration_revision",
        read_only=True,
        allow_null=True,
    )
    question = serializers.CharField(source="question_content", read_only=True)
    answer = serializers.CharField(source="message.content", read_only=True)
    duration_ms = serializers.SerializerMethodField()
    conversation_id = serializers.IntegerField(
        source="message.conversation_id",
        read_only=True,
    )
    conversation_title = serializers.CharField(
        source="message.conversation.title",
        read_only=True,
    )
    conversation_is_active = serializers.BooleanField(
        source="message.conversation.is_active",
        read_only=True,
    )
    fallback_reason = serializers.CharField(
        source="message.fallback_reason",
        read_only=True,
    )
    index = FeedbackIndexSerializer(
        source="message.knowledge_base_index",
        read_only=True,
        allow_null=True,
    )
    sources = FeedbackSourceSerializer(
        source="message.sources",
        many=True,
        read_only=True,
    )
    calendar_proposal = serializers.SerializerMethodField()

    def get_calendar_proposal(self, feedback):
        return serialize_message_result(feedback.message, include_audit=True)

    def get_duration_ms(self, obj):
        message = obj.message
        if message.completed_at is None:
            return None
        return round((message.completed_at - message.created_at).total_seconds() * 1000)

    class Meta:
        model = MessageFeedback
        fields = [
            "id",
            "rating",
            "user",
            "conversation_id",
            "conversation_title",
            "conversation_is_active",
            "question",
            "answer",
            "duration_ms",
            "functionality",
            "configuration",
            "fallback_reason",
            "updated_at",
            "index",
            "sources",
            "calendar_proposal",
        ]
        read_only_fields = fields
