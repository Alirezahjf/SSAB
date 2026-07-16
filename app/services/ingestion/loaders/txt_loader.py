from .base_loader import BaseLoader\nclass TxtLoader(BaseLoader):\n    async def load(self, fp: str) -> list:\n        return []
