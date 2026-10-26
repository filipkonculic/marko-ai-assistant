from typing import Any

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import HttpRequest
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from accounts.emails import send_password_reset_email
from accounts.exceptions import InvalidPasswordResetTokenError
from accounts.models import User


def login_user(request: HttpRequest, username: str, password: str) -> User | None:
    user = authenticate(request=request, username=username, password=password)
    if user is not None:
        login(request, user)
    return user


def logout_user(request: HttpRequest) -> None:
    logout(request)


def request_password_reset(email: str) -> None:
    user = get_user_model().objects.filter(email__iexact=email, is_active=True).first()
    if user is None or not user.has_usable_password():
        return

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    reset_url = f"{settings.FRONTEND_BASE_URL}/reset-password/{uid}/{token}"
    send_password_reset_email(user, reset_url)


@transaction.atomic
def reset_password(uid: str, token: str, password: str) -> None:
    try:
        user_id = urlsafe_base64_decode(uid).decode()
        user = (
            get_user_model()
            .objects.select_for_update()
            .get(
                pk=user_id,
                is_active=True,
            )
        )
    except (
        ValueError,
        TypeError,
        OverflowError,
        UnicodeDecodeError,
        User.DoesNotExist,
    ):
        raise InvalidPasswordResetTokenError(
            "Link za promjenu lozinke nije ispravan ili je istekao."
        ) from None

    if not default_token_generator.check_token(user, token):
        raise InvalidPasswordResetTokenError(
            "Link za promjenu lozinke nije ispravan ili je istekao."
        )
    validate_password(password, user)
    change_password(user, password)


@transaction.atomic
def create_user(validated_data: dict[str, Any]) -> User:
    values = dict(validated_data)
    groups = values.pop("groups", [])
    password = values.pop("password")
    if values.get("is_staff", False):
        groups = []
    user = get_user_model().objects.create_user(password=password, **values)
    user.groups.set(groups)
    return user


@transaction.atomic
def update_user(user: User, changes: dict[str, Any], acting_user: User) -> User:
    values = dict(changes)
    groups = values.pop("groups", None)
    if user == acting_user:
        if values.get("is_active") is False:
            raise ValidationError(
                {"is_active": ["Ne možete deaktivirati vlastiti nalog."]}
            )
        if values.get("is_staff") is False:
            raise ValidationError(
                {"is_staff": ["Ne možete ukloniti vlastita administratorska prava."]}
            )
    is_staff = values.get("is_staff", user.is_staff)
    if is_staff:
        groups = []
    for field, value in values.items():
        setattr(user, field, value)
    if values:
        user.save(update_fields=sorted(values))
    if groups is not None:
        user.groups.set(groups)
    return user


@transaction.atomic
def deactivate_user(user: User, acting_user: User) -> None:
    locked_user = get_user_model().objects.select_for_update().get(pk=user.pk)
    if locked_user == acting_user:
        raise ValidationError({"detail": ["Ne možete deaktivirati vlastiti nalog."]})
    locked_user.is_active = False
    locked_user.save(update_fields=["is_active"])


def change_password(user: User, password: str) -> User:
    user.set_password(password)
    user.save(update_fields=["password"])
    return user


def create_group(validated_data: dict[str, Any]) -> Group:
    return Group.objects.create(**validated_data)


def update_group(group: Group, changes: dict[str, Any]) -> Group:
    for field, value in changes.items():
        setattr(group, field, value)
    if changes:
        group.save(update_fields=sorted(changes))
    return group


@transaction.atomic
def delete_group(group: Group) -> None:
    locked_group = Group.objects.select_for_update().get(pk=group.pk)
    locked_group.delete()
