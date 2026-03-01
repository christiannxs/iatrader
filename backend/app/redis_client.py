"""Cliente Redis para cache de velas e sessões."""
from typing import Optional
import redis.asyncio as redis
from app.config import get_settings

_redis: Optional[redis.Redis] = None


async def get_redis() -> Optional[redis.Redis]:
    global _redis
    if _redis is None:
        try:
            settings = get_settings()
            _redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
            await _redis.ping()
        except Exception:
            _redis = None
    return _redis


def candles_key(user_id: int, broker_slug: str, asset: str = "default") -> str:
    return f"candles:{user_id}:{broker_slug}:{asset}"
