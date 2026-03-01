"""
Execution Engine: quando a estratégia gera sinal (CALL/PUT),
executa a ordem na corretora sem depender do frontend.
Pode ser chamado por worker em background (Celery/async).
"""
from typing import Optional
from app.services.broker_manager import broker_manager
from app.websocket_manager import ws_manager
from app.database import AsyncSessionLocal
from sqlalchemy import select
from app.models.broker_connection import BrokerConnection
from app.models.order import Order


async def execute_signal_for_user(
    user_id: int,
    broker_connection_id: int,
    action: str,
    amount: float,
    asset: Optional[str],
    strategy_source: str,
) -> Optional[dict]:
    """
    Executa ordem na corretora e persiste em Order.
    Retorna dados da ordem ou None em caso de falha.
    """
    if action not in ("CALL", "PUT"):
        return None

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(BrokerConnection).where(
                BrokerConnection.id == broker_connection_id,
                BrokerConnection.user_id == user_id,
                BrokerConnection.status == "connected",
            )
        )
        conn = result.scalar_one_or_none()
        if not conn or not conn.session_token:
            return None

        exec_result = await broker_manager.place_order(
            broker_slug=conn.broker_slug,
            session_token=conn.session_token,
            action=action,
            amount=amount,
            asset=asset,
        )
        if not exec_result.get("success"):
            return None

        order = Order(
            user_id=user_id,
            broker_connection_id=conn.id,
            broker_order_id=exec_result.get("order_id"),
            action=action,
            amount=amount,
            asset=asset,
            status="executed",
            strategy_source=strategy_source,
        )
        db.add(order)
        await db.commit()
        await db.refresh(order)

        # Notificar frontend via WebSocket
        await ws_manager.send_signal(
            user_id,
            {
                "order_id": order.id,
                "broker_order_id": order.broker_order_id,
                "action": action,
                "amount": amount,
                "status": "executed",
            },
        )
        return {"order_id": order.id, "broker_order_id": order.broker_order_id, "status": "executed"}
