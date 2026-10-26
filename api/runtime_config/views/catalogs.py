from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from runtime_config.models import EmbeddingModel, LLMEndpoint, RerankerModel
from runtime_config.serializers import (
    EmbeddingModelSerializer,
    LLMEndpointSerializer,
    RerankerModelSerializer,
)
from runtime_config.services.llm_endpoints import (
    check_llm_endpoint,
    create_llm_endpoint,
    deactivate_llm_endpoint,
    update_llm_endpoint,
)
from runtime_config.views.errors import raise_api_validation


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def llm_endpoint_list(request):
    if request.method == "GET":
        return Response(
            LLMEndpointSerializer(
                LLMEndpoint.objects.filter(is_active=True), many=True
            ).data
        )

    serializer = LLMEndpointSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    endpoint = create_llm_endpoint(serializer.validated_data)
    return Response(
        LLMEndpointSerializer(endpoint).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAdminUser])
def llm_endpoint_detail(request, endpoint_id):
    endpoint = get_object_or_404(LLMEndpoint, pk=endpoint_id, is_active=True)
    if request.method == "GET":
        return Response(LLMEndpointSerializer(endpoint).data)
    if request.method == "DELETE":
        try:
            deactivate_llm_endpoint(endpoint)
        except DjangoValidationError as error:
            raise_api_validation(error)
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = LLMEndpointSerializer(endpoint, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    try:
        endpoint = update_llm_endpoint(endpoint, serializer.validated_data)
    except DjangoValidationError as error:
        raise_api_validation(error)
    return Response(LLMEndpointSerializer(endpoint).data)


@api_view(["POST"])
@permission_classes([IsAdminUser])
def llm_endpoint_check(request, endpoint_id):
    endpoint = get_object_or_404(LLMEndpoint, pk=endpoint_id, is_active=True)
    result = check_llm_endpoint(endpoint)
    return Response(
        {
            "endpoint_id": endpoint.pk,
            "available": result.available,
            "models": result.models,
            "error": result.error,
            "checked_at": result.checked_at,
        }
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def embedding_model_list(request):
    return Response(
        EmbeddingModelSerializer(EmbeddingModel.objects.all(), many=True).data
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def embedding_model_detail(request, model_id):
    model = get_object_or_404(EmbeddingModel, pk=model_id)
    return Response(EmbeddingModelSerializer(model).data)


@api_view(["GET"])
@permission_classes([IsAdminUser])
def reranker_model_list(request):
    return Response(
        RerankerModelSerializer(RerankerModel.objects.all(), many=True).data
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def reranker_model_detail(request, model_id):
    model = get_object_or_404(RerankerModel, pk=model_id)
    return Response(RerankerModelSerializer(model).data)
