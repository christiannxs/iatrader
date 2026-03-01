"""Conexão com corretoras - POST /api/brokers/connect e listagem."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.models.broker_connection import BrokerConnection
from app.schemas.broker import BrokerConnectRequest, BrokerConnectionResponse, BrokerInfo
from app.core.deps import get_current_user
from app.services.broker_manager import broker_manager

router = APIRouter(prefix="/brokers", tags=["brokers"])


@router.get("/", response_model=list[BrokerInfo])
async def list_available_brokers():
    """Lista corretoras disponíveis para conexão."""
    return broker_manager.get_available_brokers()


@router.post("/connect", response_model=BrokerConnectionResponse)
async def connect_broker(
    payload: BrokerConnectRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Conecta à corretora. O backend autentica na corretora e mantém a sessão.
    Payload: broker_slug, username (email da corretora), password.
    """
    if not broker_manager.is_broker_available(payload.broker_slug):
        raise HTTPException(status_code=400, detail=f"Corretora '{payload.broker_slug}' não disponível")

    # Autenticação na corretora (via adapter)
    result = await broker_manager.connect(
        broker_slug=payload.broker_slug,
        username=payload.username,
        password=payload.password,
    )
    if not result.get("success"):
        raise HTTPException(
            status_code=401,
            detail=result.get("message", "Falha ao conectar na corretora"),
        )

    # Verificar se já existe conexão para este user + broker
    existing = await db.execute(
        select(BrokerConnection).where(
            BrokerConnection.user_id == user.id,
            BrokerConnection.broker_slug == payload.broker_slug,
        )
    )
    conn = existing.scalar_one_or_none()
    if conn:
        conn.username = payload.username
        conn.session_token = result.get("session_token")
        conn.status = "connected"
        conn.error_message = None
        conn.balance = result.get("balance")
        await db.flush()
        await db.refresh(conn)
    else:
        conn = BrokerConnection(
            user_id=user.id,
            broker_slug=payload.broker_slug,
            username=payload.username,
            session_token=result.get("session_token"),
            status="connected",
            balance=result.get("balance"),
        )
        db.add(conn)
        await db.flush()
        await db.refresh(conn)

    return BrokerConnectionResponse.model_validate(conn)


@router.get("/connections", response_model=list[BrokerConnectionResponse])
async def my_connections(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Lista conexões de corretoras do usuário."""
    result = await db.execute(
        select(BrokerConnection).where(BrokerConnection.user_id == user.id).order_by(BrokerConnection.created_at.desc())
    )
    connections = result.scalars().all()
    return [BrokerConnectionResponse.model_validate(c) for c in connections]


@router.delete("/connections/{connection_id}")
async def disconnect_broker(
    connection_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(BrokerConnection).where(
            BrokerConnection.id == connection_id,
            BrokerConnection.user_id == user.id,
        )
    )
    conn = result.scalar_one_or_none()
    if not conn:
        raise HTTPException(status_code=404, detail="Conexão não encontrada")
    conn.status = "disconnected"
    conn.session_token = None
    await db.flush()
    return {"ok": True, "message": "Desconectado"}
