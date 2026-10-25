from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers


def raise_api_validation(error: DjangoValidationError):
    if hasattr(error, "message_dict"):
        raise serializers.ValidationError(error.message_dict) from error
    raise serializers.ValidationError(error.messages) from error
