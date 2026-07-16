"""
Sentence Transformer Embedding (Local)
--------------------------------------
"""
from sentence_transformers import SentenceTransformer
import numpy as np
from .base_embedder import BaseEmbedder


class SentenceTransformerEmbedder(BaseEmbedder):
    """Embedding با مدل‌های محلی SentenceTransformers."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        super().__init__(model_name)
        self.model = SentenceTransformer(model_name)

    async def get_embeddings(self, texts: list) -> list:
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

    def get_model_info(self) -> dict:
        return {"provider": "sentence_transformer", "model": self.model_name}
