"""Auth Middleware"""
class AuthMiddleware:
    async def check(self, update: object, context: object) -> bool:
        return True
