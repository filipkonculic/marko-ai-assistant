from django.contrib.auth import authenticate, get_user_model, login, logout
from django.db import transaction


def login_user(request, username: str, password: str):
    user = authenticate(request=request, username=username, password=password)
    if user is not None:
        login(request, user)
    return user


def logout_user(request) -> None:
    logout(request)


@transaction.atomic
def create_user(validated_data):
    values = dict(validated_data)
    groups = values.pop("groups", [])
    password = values.pop("password")
    user = get_user_model().objects.create_user(password=password, **values)
    user.groups.set(groups)
    return user
