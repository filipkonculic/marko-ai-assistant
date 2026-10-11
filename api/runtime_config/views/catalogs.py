from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from runtime_config.serializers import (
    EmbeddingModelSerializer,
    LLMEndpointSerializer,
    RerankerModelSerializer,
)
from runtime_config.models import EmbeddingModel, LLMEndpoint, RerankerModel
from runtime_config.services.catalogs import (
    create_llm_endpoint,
    update_llm_endpoint,
)
from runtime_config.services.llm_endpoints import check_llm_endpoint
from runtime_config.views.common import raise_api_validation


def _retrieve_or_update(request, queryset, serializer_class, update_service, object_id):
    instance = get_object_or_404(queryset, pk=object_id)
    if request.method == "GET":
        return Response(serializer_class(instance).data)

    serializer = serializer_class(instance, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    try:
        instance = update_service(instance, serializer.validated_data)
    except DjangoValidationError as error:
        raise_api_validation(error)
    return Response(serializer_class(instance).data)


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def llm_endpoint_list(request):
    if request.method == "GET":
        return Response(
            LLMEndpointSerializer(LLMEndpoint.objects.all(), many=True).data
        )

    serializer = LLMEndpointSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    endpoint = create_llm_endpoint(serializer.validated_data)
    return Response(
        LLMEndpointSerializer(endpoint).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PATCH"])
@permission_classes([IsAdminUser])
def llm_endpoint_detail(request, endpoint_id):
    return _retrieve_or_update(
        request,
        LLMEndpoint.objects.all(),
        LLMEndpointSerializer,
        update_llm_endpoint,
        endpoint_id,
    )


@api_view(["POST"])
@permission_classes([IsAdminUser])
def llm_endpoint_check(request, endpoint_id):
    endpoint = get_object_or_404(LLMEndpoint, pk=endpoint_id)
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
    return Response(
        EmbeddingModelSerializer(model).data
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def reranker_model_list(request):
    return Response(RerankerModelSerializer(RerankerModel.objects.all(), many=True).data)


@api_view(["GET"])
@permission_classes([IsAdminUser])
def reranker_model_detail(request, model_id):
    model = get_object_or_404(RerankerModel, pk=model_id)
    return Response(
        RerankerModelSerializer(model).data
    )
