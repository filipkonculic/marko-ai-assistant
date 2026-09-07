from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from accounts.serializers import LoginSerializer, UserSerializer
from accounts.services import login_user, logout_user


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
        return Response({"detail": "Invalid username or password."}, status=400)
    return Response({
        "user": UserSerializer(user).data,
        "csrfToken": get_token(request),
    })


@never_cache
@api_view(["GET"])
def current_user(request):
    return Response(UserSerializer(request.user).data)


@never_cache
@api_view(["POST"])
def logout_view(request):
    logout_user(request)
    return Response(status=204)
