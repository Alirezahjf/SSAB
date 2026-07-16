"""Cache Service (Redis)"""
import redis

class CacheService:
    def __init__(self):
        try:
            self.client = redis.from_url("redis://localhost:6379/0")
        except Exception:
            self.client = None

    def get(self, key: str):
        return self.client.get(key) if self.client else None

    def set(self, key: str, value: str, ttl: int = 3600):
        if self.client:
            self.client.setex(key, ttl, value)
