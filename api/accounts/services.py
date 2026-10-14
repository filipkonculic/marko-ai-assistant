from typing import Any

from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import HttpRequest

from accounts.models import User


def login_user(request: HttpRequest, username: str, password: str) -> User | None:
    user = authenticate(request=request, username=username, password=password)
    if user is not None:
        login(request, user)
    return user


def logout_user(request: HttpRequest) -> None:
    logout(request)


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
