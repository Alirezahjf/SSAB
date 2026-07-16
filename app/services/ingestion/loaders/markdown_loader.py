from .base_loader import BaseLoader\nclass MarkdownLoader(BaseLoader):\n    async def load(self, fp: str) -> list:\n        return []
