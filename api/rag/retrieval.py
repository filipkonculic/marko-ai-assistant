from sentence_transformers import SentenceTransformer

from config.assistant_configuration import AssistantConfiguration
from vector.factory import create_vector_store


class RetrievalService:
    def __init__(self, model, vector_store):
        self.model = model
        self.vector_store = vector_store

    @classmethod
    def from_configuration(cls, configuration: AssistantConfiguration):
        model = SentenceTransformer(configuration.embedding_model_name)
        vector_store = create_vector_store(configuration.retrieval_index)
        return cls(model, vector_store)

    def search(self, query: str, top_k: int, min_score: float | None) -> list[dict]:
        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True,
        )[0]
        return self.vector_store.search(query_embedding, top_k, min_score)
