from django.conf import settings
from sentence_transformers import SentenceTransformer

from config.assistant_configuration import AssistantConfiguration
from knowledge.models import DocumentChunk
from vector.configuration import VectorStoreConfiguration
from vector.factory import create_vector_store


class RetrievalService:
    def __init__(self, model, vector_store, knowledge_base_index_id: int):
        self.model = model
        self.vector_store = vector_store
        self.knowledge_base_index_id = knowledge_base_index_id

    @classmethod
    def from_configuration(
        cls,
        configuration: AssistantConfiguration,
        vector_store_configuration: VectorStoreConfiguration,
        knowledge_base_index_id: int,
    ):
        model = SentenceTransformer(
            configuration.embedding_model_name,
            cache_folder=str(settings.MODEL_CACHE_ROOT),
        )
        vector_store = create_vector_store(vector_store_configuration)
        return cls(model, vector_store, knowledge_base_index_id)

    def search(
        self, query: str, user, top_k: int, min_score: float | None
    ) -> list[dict]:
        accessible_chunks = DocumentChunk.objects.filter(
            document_version__is_active=True,
            document_version__document__is_active=True,
            knowledge_base_index_id=self.knowledge_base_index_id,
        )
        if not user.is_staff:
            accessible_chunks = accessible_chunks.filter(
                document_version__document__allowed_groups__in=user.groups.all(),
            ).distinct()

        allowed_chunk_ids = set(accessible_chunks.values_list("id", flat=True))
        if not allowed_chunk_ids:
            return []

        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True,
        )[0]
        results = self.vector_store.search(
            query_embedding,
            top_k,
            min_score,
            allowed_chunk_ids,
        )
        chunks = {
            chunk.id: chunk
            for chunk in accessible_chunks.filter(
                id__in=[result.chunk_id for result in results],
            ).select_related("document_version__document")
        }

        candidates = []
        for result in results:
            chunk = chunks.get(result.chunk_id)
            if chunk is None:
                continue
            version = chunk.document_version
            candidates.append(
                {
                    "chunk_id": str(chunk.id),
                    "source_document": version.original_filename,
                    "document_title": version.document.title,
                    "section_title": chunk.section_title,
                    "text": chunk.text,
                    "embedding_score": result.score,
                }
            )
        return candidates
