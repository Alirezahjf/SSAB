"""
OpenAI Embedding Provider
-------------------------
"""
from .base_embedder import BaseEmbedder
from openai import AsyncOpenAI


class OpenAIEmbedder(BaseEmbedder):
    """Embedding با OpenAI."""

    def __init__(self, api_key: str, base_url: str = None, model_name: str = "text-embedding-3-small") -> None:
        super().__init__(model_name)
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)

    async def get_embeddings(self, texts: list) -> list:
        resp = await self.client.embeddings.create(model=self.model_name, input=texts)
        return [item.embedding for item in resp.data]

    def get_model_info(self) -> dict:
        return {"provider": "openai", "model": self.model_name}
