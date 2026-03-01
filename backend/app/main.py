"""Aplicação FastAPI - iATrader."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.api import auth, brokers, orders, websocket_routes, candles
from app.redis_client import get_redis

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    # cleanup if needed
    redis = await get_redis()
    if redis:
        await redis.close()


app = FastAPI(
    title=settings.APP_NAME,
    description="Plataforma de automação de trading com backend centralizado. Opera 24h no servidor.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(brokers.router, prefix="/api")
app.include_router(orders.router, prefix="/api")
app.include_router(candles.router, prefix="/api")
app.include_router(websocket_routes.router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok", "app": settings.APP_NAME}
