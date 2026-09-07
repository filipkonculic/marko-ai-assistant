from django.contrib.auth import authenticate, login, logout


def login_user(request, username: str, password: str):
    user = authenticate(request=request, username=username, password=password)
    if user is not None:
        login(request, user)
    return user


def logout_user(request) -> None:
    logout(request)
