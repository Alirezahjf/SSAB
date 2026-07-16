from .base_loader import BaseLoader\nclass PdfLoader(BaseLoader):\n    async def load(self, fp: str) -> list:\n        return []
