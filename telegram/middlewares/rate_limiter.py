"""Rate Limiter Middleware"""
class RateLimiterMiddleware:
    async def check(self, update: object, context: object) -> bool:
        return True
