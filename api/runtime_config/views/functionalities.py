from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from runtime_config.serializers import FunctionalitySerializer
from runtime_config.views.common import functionalities


@api_view(["GET"])
@permission_classes([IsAdminUser])
def functionality_list(request):
    return Response(FunctionalitySerializer(functionalities(), many=True).data)


@api_view(["GET"])
@permission_classes([IsAdminUser])
def functionality_detail(request, functionality_code):
    functionality = get_object_or_404(
        functionalities(),
        code=functionality_code,
    )
    return Response(FunctionalitySerializer(functionality).data)
