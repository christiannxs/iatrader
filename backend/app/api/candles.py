"""Endpoint de velas (cache Redis)."""
from fastapi import APIRouter, Depends
from app.core.deps import get_current_user
from app.models.user import User
from app.services.candle_service import get_cached_candles, generate_simulated_candle, store_candles
from app.websocket_manager import ws_manager

router = APIRouter(prefix="/candles", tags=["candles"])


@router.get("/")
async def get_candles(
    broker_slug: str,
    asset: str = "default",
    user: User = Depends(get_current_user),
):
    """Retorna velas em cache (Redis). Backend recebe da corretora e armazena aqui."""
    candles = await get_cached_candles(user.id, broker_slug, asset)
    if not candles:
        # Simular algumas velas iniciais para demo
        candles = []
        price = 1.0
        for _ in range(20):
            c = generate_simulated_candle(price)
            candles.append(c)
            price = c["close"]
        await store_candles(user.id, broker_slug, asset, candles)
    return {"candles": candles}
