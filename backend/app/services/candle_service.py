"""Cache de velas em Redis e geração simulada para desenvolvimento."""
import json
import random
import time
from typing import Optional
from app.redis_client import get_redis, candles_key


async def store_candles(user_id: int, broker_slug: str, asset: str, candles: list):
    """Armazena velas no Redis (cache)."""
    r = await get_redis()
    if not r:
        return
    key = candles_key(user_id, broker_slug, asset)
    await r.setex(key, 3600, json.dumps(candles[-100:]))  # últimas 100


async def get_cached_candles(user_id: int, broker_slug: str, asset: str = "default") -> list:
    """Recupera velas do cache."""
    r = await get_redis()
    if not r:
        return []
    key = candles_key(user_id, broker_slug, asset)
    data = await r.get(key)
    return json.loads(data) if data else []


def generate_simulated_candle(last_price: Optional[float] = None) -> dict:
    """Gera uma vela simulada (OHLC)."""
    base = last_price or 1.0
    change = random.uniform(-0.01, 0.01)
    open_p = base
    close_p = base * (1 + change)
    high = max(open_p, close_p) * (1 + random.uniform(0, 0.005))
    low = min(open_p, close_p) * (1 - random.uniform(0, 0.005))
    return {
        "time": int(time.time()),
        "open": round(open_p, 5),
        "high": round(high, 5),
        "low": round(low, 5),
        "close": round(close_p, 5),
    }
