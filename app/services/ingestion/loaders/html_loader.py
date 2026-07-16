from .base_loader import BaseLoader\nclass HtmlLoader(BaseLoader):\n    async def load(self, fp: str) -> list:\n        return []
