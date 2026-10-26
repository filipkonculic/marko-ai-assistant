from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from runtime_config.exceptions import (
    ConfigurationRevisionError,
    FunctionalityUnavailableError,
)
from runtime_config.models import ConfigurationProfile, Functionality
from runtime_config.serializers import (
    ConfigurationProfileSerializer,
    ConfigurationRevisionSerializer,
    FunctionalityContextSerializer,
    ProfileListQuerySerializer,
)
from runtime_config.services import (
    create_configuration_profile,
    create_draft_revision,
    create_empty_draft_revision,
    deactivate_configuration_profile,
    update_configuration_profile,
)
from runtime_config.views.errors import raise_api_validation


def _profile_records():
    return ConfigurationProfile.objects.select_related(
        "functionality",
        "current_revision",
    )


def _active_profile_queryset():
    return _profile_records().filter(
        functionality__is_active=True,
        is_active=True,
    )


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def profile_list(request):
    if request.method == "GET":
        query = ProfileListQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        result = _active_profile_queryset().filter(
            functionality__code=query.validated_data["functionality_code"]
        )
        return Response(ConfigurationProfileSerializer(result, many=True).data)

    context = FunctionalityContextSerializer(data=request.data)
    context.is_valid(raise_exception=True)
    functionality = get_object_or_404(
        Functionality,
        code=context.validated_data["functionality_code"],
        is_active=True,
    )
    profile_data = request.data.copy()
    profile_data.pop("functionality_code", None)
    serializer = ConfigurationProfileSerializer(data=profile_data)
    serializer.is_valid(raise_exception=True)
    if functionality.configurations.filter(
        name=serializer.validated_data["name"]
    ).exists():
        raise serializers.ValidationError(
            {"name": ["Profil s ovim nazivom već postoji."]}
        )
    try:
        profile = create_configuration_profile(
            functionality,
            **serializer.validated_data,
            user=request.user,
        )
    except (ConfigurationRevisionError, FunctionalityUnavailableError) as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    except IntegrityError as error:
        raise serializers.ValidationError(
            {"name": ["Profil s ovim nazivom već postoji."]}
        ) from error
    return Response(
        ConfigurationProfileSerializer(profile).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAdminUser])
def profile_detail(request, profile_id):
    if request.method == "GET":
        profile = get_object_or_404(_profile_records(), pk=profile_id)
        return Response(ConfigurationProfileSerializer(profile).data)
    profile = get_object_or_404(_active_profile_queryset(), pk=profile_id)
    if request.method == "DELETE":
        try:
            deactivate_configuration_profile(profile)
        except ConfigurationRevisionError as error:
            return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = ConfigurationProfileSerializer(
        profile,
        data=request.data,
        partial=True,
    )
    serializer.is_valid(raise_exception=True)
    try:
        profile = update_configuration_profile(profile, serializer.validated_data)
    except ConfigurationRevisionError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    except IntegrityError as error:
        raise serializers.ValidationError(
            {"name": ["Profil s ovim nazivom već postoji."]}
        ) from error
    return Response(ConfigurationProfileSerializer(profile).data)


@api_view(["POST"])
@permission_classes([IsAdminUser])
def profile_draft(request, profile_id):
    profile = get_object_or_404(_active_profile_queryset(), pk=profile_id)
    try:
        if request.data:
            raise serializers.ValidationError(
                {
                    "detail": [
                        "Pri kreiranju nacrta nije moguće slati konfiguracijska polja."
                    ]
                }
            )
        revision = (
            create_draft_revision(profile, request.user)
            if profile.revisions.exists()
            else create_empty_draft_revision(profile, request.user)
        )
    except DjangoValidationError as error:
        raise_api_validation(error)
    except ConfigurationRevisionError as error:
        return Response({"detail": str(error)}, status=status.HTTP_409_CONFLICT)
    return Response(
        ConfigurationRevisionSerializer(revision).data,
        status=status.HTTP_201_CREATED,
    )
