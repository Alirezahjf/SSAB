"""Language Middleware"""
class LanguageMiddleware:
    async def detect(self, text: str) -> str:
        return "fa"
