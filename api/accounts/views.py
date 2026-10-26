from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError as DjangoValidationError
from django.middleware.csrf import get_token
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache
from rest_framework import serializers, status
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response

from accounts.exceptions import InvalidPasswordResetTokenError
from accounts.serializers import (
    AdminGroupSerializer,
    AdminPasswordSerializer,
    AdminUserCreateSerializer,
    AdminUserSerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    UserSerializer,
)
from accounts.services import (
    change_password,
    create_group,
    create_user,
    deactivate_user,
    delete_group,
    login_user,
    logout_user,
    request_password_reset,
    reset_password,
    update_group,
    update_user,
)


def _admin_user_records():
    return (
        get_user_model().objects.all().prefetch_related("groups").order_by("username")
    )


def _admin_users():
    return _admin_user_records().filter(is_active=True)


def _admin_groups():
    return Group.objects.order_by("name")


@never_cache
@api_view(["GET"])
@permission_classes([AllowAny])
def csrf_token(request):
    return Response({"csrfToken": get_token(request)})


@never_cache
@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    # DRF checks session CSRF only for authenticated users; login must also
    # check anonymous requests before accepting credentials.
    SessionAuthentication().enforce_csrf(request)
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = login_user(request, **serializer.validated_data)
    if user is None:
        return Response(
            {"detail": "Korisničko ime ili lozinka nisu ispravni."}, status=400
        )
    return Response(
        {
            "user": UserSerializer(user).data,
            "csrfToken": get_token(request),
        }
    )


@never_cache
@api_view(["POST"])
@permission_classes([AllowAny])
def reset_request(request):
    serializer = PasswordResetRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    request_password_reset(serializer.validated_data["email"])
    return Response(status=status.HTTP_204_NO_CONTENT)


@never_cache
@api_view(["POST"])
@permission_classes([AllowAny])
def reset_confirm(request):
    serializer = PasswordResetConfirmSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        reset_password(
            serializer.validated_data["uid"],
            serializer.validated_data["token"],
            serializer.validated_data["password"],
        )
    except InvalidPasswordResetTokenError as error:
        raise serializers.ValidationError({"detail": str(error)}) from error
    except DjangoValidationError as error:
        raise serializers.ValidationError({"password": error.messages}) from error
    return Response(status=status.HTTP_204_NO_CONTENT)


@never_cache
@api_view(["GET"])
def current_user(request):
    return Response(UserSerializer(request.user).data)


@never_cache
@api_view(["POST"])
def logout_view(request):
    logout_user(request)
    return Response(status=204)


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def admin_user_list(request):
    if request.method == "GET":
        return Response(AdminUserSerializer(_admin_users(), many=True).data)

    serializer = AdminUserCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = create_user(serializer.validated_data)
    return Response(
        AdminUserSerializer(user).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAdminUser])
def admin_user_detail(request, user_id):
    if request.method == "GET":
        user = get_object_or_404(_admin_user_records(), pk=user_id)
        return Response(AdminUserSerializer(user).data)

    user = get_object_or_404(_admin_users(), pk=user_id)
    if request.method == "DELETE":
        try:
            deactivate_user(user, request.user)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.message_dict) from error
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = AdminUserSerializer(
        user,
        data=request.data,
        partial=True,
        context={"request": request},
    )
    serializer.is_valid(raise_exception=True)
    try:
        user = update_user(user, serializer.validated_data, request.user)
    except DjangoValidationError as error:
        raise serializers.ValidationError(error.message_dict) from error
    return Response(AdminUserSerializer(user).data)


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_user_password(request, user_id):
    user = get_object_or_404(get_user_model(), pk=user_id, is_active=True)
    serializer = AdminPasswordSerializer(user, data=request.data)
    serializer.is_valid(raise_exception=True)
    change_password(user, serializer.validated_data["password"])
    if user == request.user:
        update_session_auth_hash(request, user)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def admin_group_list(request):
    if request.method == "GET":
        return Response(AdminGroupSerializer(_admin_groups(), many=True).data)

    serializer = AdminGroupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    group = create_group(serializer.validated_data)
    return Response(
        AdminGroupSerializer(group).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAdminUser])
def admin_group_detail(request, group_id):
    group = get_object_or_404(_admin_groups(), pk=group_id)
    if request.method == "GET":
        return Response(AdminGroupSerializer(group).data)
    if request.method == "DELETE":
        delete_group(group)
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = AdminGroupSerializer(group, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    group = update_group(group, serializer.validated_data)
    return Response(AdminGroupSerializer(group).data)
