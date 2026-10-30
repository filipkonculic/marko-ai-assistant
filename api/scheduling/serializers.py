from django.conf import settings
from rest_framework import serializers

from scheduling.integrations import is_same_server_url
from scheduling.models import CalendarEventProposal, NextcloudCalendarAccount

CALENDAR_PROPOSAL_FIELDS = [
    "id",
    "title",
    "description",
    "location",
    "is_all_day",
    "starts_at",
    "ends_at",
    "starts_on",
    "ends_on",
    "timezone",
    "status",
    "approved_at",
]


class CalendarEventProposalSerializer(serializers.ModelSerializer):
    class Meta:
        model = CalendarEventProposal
        fields = CALENDAR_PROPOSAL_FIELDS
        read_only_fields = fields


class CalendarEventProposalAuditSerializer(serializers.ModelSerializer):
    class Meta:
        model = CalendarEventProposal
        fields = [
            *CALENDAR_PROPOSAL_FIELDS,
            "initial_values",
            "destination_calendar_display_name",
        ]
        read_only_fields = fields


class CalendarEventProposalUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CalendarEventProposal
        fields = [
            "title",
            "description",
            "location",
            "is_all_day",
            "starts_at",
            "ends_at",
            "starts_on",
            "ends_on",
        ]

    def validate(self, attrs):
        is_all_day = attrs.get("is_all_day", self.instance.is_all_day)
        if is_all_day:
            attrs["starts_at"] = None
            attrs["ends_at"] = None
            starts = attrs.get("starts_on", self.instance.starts_on)
            ends = attrs.get("ends_on", self.instance.ends_on)
        else:
            attrs["starts_on"] = None
            attrs["ends_on"] = None
            starts = attrs.get("starts_at", self.instance.starts_at)
            ends = attrs.get("ends_at", self.instance.ends_at)
        if (starts is None) != (ends is None):
            raise serializers.ValidationError(
                "Početak i završetak moraju biti uneseni zajedno."
            )
        if starts is not None and ends <= starts:
            raise serializers.ValidationError("Završetak mora biti nakon početka.")
        return attrs


class NextcloudCalendarAccountCheckSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=255)
    app_password = serializers.CharField(
        required=False,
        allow_blank=True,
        trim_whitespace=False,
    )


class NextcloudCalendarAccountSerializer(serializers.ModelSerializer):
    app_password = serializers.CharField(
        write_only=True,
        required=True,
        allow_blank=False,
        trim_whitespace=False,
        style={"input_type": "password"},
    )
    has_app_password = serializers.SerializerMethodField()

    class Meta:
        model = NextcloudCalendarAccount
        fields = [
            "username",
            "app_password",
            "has_app_password",
            "calendar_url",
            "calendar_display_name",
        ]
        read_only_fields = ["has_app_password"]

    def get_has_app_password(self, account):
        return bool(account.encrypted_app_password)

    def validate_calendar_url(self, value):
        if settings.NEXTCLOUD_BASE_URL:
            if not is_same_server_url(settings.NEXTCLOUD_BASE_URL, value):
                raise serializers.ValidationError(
                    "Kalendar mora pripadati konfigurisanom Nextcloud serveru."
                )
        return value
