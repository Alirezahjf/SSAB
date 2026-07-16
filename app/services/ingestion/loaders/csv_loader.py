from .base_loader import BaseLoader\nclass CsvLoader(BaseLoader):\n    async def load(self, fp: str) -> list:\n        return []
