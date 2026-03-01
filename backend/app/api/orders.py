"""Ordens - listagem e execução (execução real no Execution Engine)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.broker_connection import BrokerConnection
from app.models.order import Order
from app.schemas.order import OrderResponse, OrderCreate
from app.core.deps import get_current_user
from app.services.broker_manager import broker_manager

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/", response_model=list[OrderResponse])
async def list_orders(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 50,
):
    result = await db.execute(
        select(Order).where(Order.user_id == user.id).order_by(Order.created_at.desc()).limit(limit)
    )
    orders = result.scalars().all()
    return [OrderResponse.model_validate(o) for o in orders]


@router.post("/", response_model=OrderResponse)
async def create_order(
    payload: OrderCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cria e executa ordem na corretora (backend executa, não o navegador)."""
    action = payload.action
    amount = payload.amount
    asset = payload.asset
    connection_id = payload.broker_connection_id

    result = await db.execute(
        select(BrokerConnection).where(
            BrokerConnection.id == connection_id,
            BrokerConnection.user_id == user.id,
            BrokerConnection.status == "connected",
        )
    )
    conn = result.scalar_one_or_none()
    if not conn or not conn.session_token:
        raise HTTPException(status_code=400, detail="Conexão com corretora inválida ou desconectada")

    # Executar ordem na corretora
    exec_result = await broker_manager.place_order(
        broker_slug=conn.broker_slug,
        session_token=conn.session_token,
        action=action,
        amount=amount,
        asset=asset,
    )
    if not exec_result.get("success"):
        raise HTTPException(status_code=400, detail=exec_result.get("message", "Falha ao executar ordem"))

    order = Order(
        user_id=user.id,
        broker_connection_id=conn.id,
        broker_order_id=exec_result.get("order_id"),
        action=action,
        amount=amount,
        asset=asset,
        status="executed",
        strategy_source=payload.strategy_source,
    )
    db.add(order)
    await db.flush()
    await db.refresh(order)
    return OrderResponse.model_validate(order)
