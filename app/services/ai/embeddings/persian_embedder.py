"""
Persian Embedding Provider (بهینه برای فارسی)
---------------------------------------------
از مدل‌های بهینه‌شده برای فارسی مانند ParsBERT یا مدل‌های فارسی SentenceTransformers استفاده می‌کند.
"""
from sentence_transformers import SentenceTransformer
from .base_embedder import BaseEmbedder


class PersianEmbedder(BaseEmbedder):
    """Embedding بهینه برای زبان فارسی."""

    def __init__(self, model_name: str = "parsbert-base-uncased") -> None:
        super().__init__(model_name)
        # در صورت وجود مدل فارسی بارگذاری می‌شود؛ در غیر این صورت fallback
        try:
            self.model = SentenceTransformer(model_name)
        except Exception:
            self.model = SentenceTransformer("all-MiniLM-L6-v2")
            self.model_name = "all-MiniLM-L6-v2"

    async def get_embeddings(self, texts: list) -> list:
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

    def get_model_info(self) -> dict:
        return {"provider": "persian", "model": self.model_name, "optimized_for": "fa"}
