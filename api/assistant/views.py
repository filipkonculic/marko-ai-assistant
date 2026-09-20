import logging

from rest_framework.decorators import api_view
from rest_framework.response import Response

from assistant.services import get_assistant_service
from assistant.exceptions import (
    LanguageModelResponseError,
    LanguageModelTimeoutError,
    LanguageModelUnavailableError,
)


logger = logging.getLogger(__name__)


@api_view(["POST"])
def answer_question(request):
    payload = request.data

    if not isinstance(payload, dict):
        return Response({"error": "Request body must be a JSON object."}, status=400)

    question = payload.get("question")
    if not isinstance(question, str) or not question.strip():
        return Response({"error": "A non-empty question is required."}, status=400)

    try:
        result = get_assistant_service().answer(question.strip(), request.user)
    except LanguageModelUnavailableError:
        return Response({"error": "The local language model is not available."}, status=503)
    except LanguageModelTimeoutError:
        return Response({"error": "The local language model timed out."}, status=504)
    except LanguageModelResponseError:
        logger.exception("The language model returned an invalid response")
        return Response({"error": "The local language model returned an invalid response."}, status=502)
    except Exception:
        logger.exception("Unexpected assistant failure")
        return Response({"error": "The assistant could not process the request."}, status=500)

    return Response(
        {
            "answer": result.answer,
            "sources": [
                {
                    "chunk_id": str(source.chunk_id),
                    "document_title": source.document_title,
                    "original_filename": source.original_filename,
                    "section_title": source.section_title,
                    "label": source.label,
                }
                for source in result.sources
            ],
        }
    )
