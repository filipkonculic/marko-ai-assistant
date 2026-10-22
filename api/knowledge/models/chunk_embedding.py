from django.db import models
from pgvector.django import VectorField

from knowledge.models.document_chunk import DocumentChunk


class ChunkEmbedding(models.Model):
    chunk = models.OneToOneField(
        DocumentChunk,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name="embedding",
    )
    vector = VectorField()

    def __str__(self) -> str:
        return f"Embedding for chunk {self.chunk_id}"
