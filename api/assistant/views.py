import json
import logging

from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from assistant.services import get_assistant_service
from assistant.exceptions import (
    LanguageModelResponseError,
    LanguageModelTimeoutError,
    LanguageModelUnavailableError,
)


logger = logging.getLogger(__name__)


@csrf_exempt
@require_POST
def answer_question(request: HttpRequest) -> JsonResponse:
    try:
        payload = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Request body must be valid JSON."}, status=400)

    if not isinstance(payload, dict):
        return JsonResponse({"error": "Request body must be a JSON object."}, status=400)

    question = payload.get("question")
    if not isinstance(question, str) or not question.strip():
        return JsonResponse({"error": "A non-empty question is required."}, status=400)

    try:
        result = get_assistant_service().answer(question.strip())
    except LanguageModelUnavailableError:
        return JsonResponse({"error": "The local language model is not available."}, status=503)
    except LanguageModelTimeoutError:
        return JsonResponse({"error": "The local language model timed out."}, status=504)
    except LanguageModelResponseError:
        logger.exception("The language model returned an invalid response")
        return JsonResponse({"error": "The local language model returned an invalid response."}, status=502)
    except Exception:
        logger.exception("Unexpected assistant failure")
        return JsonResponse({"error": "The assistant could not process the request."}, status=500)

    return JsonResponse({"answer": result.answer, "sources": result.sources})
