"""Base Loader"""
from abc import ABC, abstractmethod
from typing import List

class BaseLoader(ABC):
    @abstractmethod
    async def load(self, file_path: str) -> List[str]: ...
