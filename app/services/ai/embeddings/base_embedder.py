"""
ماژول پایه و انتزاعی Embedding Providers
------------------------------------------
"""
from abc import ABC, abstractmethod
from typing import List


class BaseEmbedder(ABC):
    """کلاس پایه برای همه Embedding Providers."""

    def __init__(self, model_name: str = "text-embedding-3-small") -> None:
        self.model_name = model_name

    @abstractmethod
    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        ...

    @abstractmethod
    def get_model_info(self) -> dict:
        ...
