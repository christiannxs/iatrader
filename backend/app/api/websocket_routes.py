"""WebSocket: envio de velas e sinais em tempo real para o frontend."""
import json
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.websocket_manager import ws_manager
from app.core.security import decode_access_token
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.user import User

router = APIRouter(tags=["websocket"])


async def get_user_from_token(token: str) -> Optional[User]:
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        return None
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.id == int(payload["sub"])))
        return result.scalar_one_or_none()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Conexão WebSocket. Cliente envia ?token=JWT para autenticar."""
    await websocket.accept()
    token = websocket.query_params.get("token")
    user = await get_user_from_token(token) if token else None
    if not user:
        await websocket.send_json({"type": "error", "message": "Token inválido"})
        await websocket.close()
        return

    await ws_manager.connect(websocket, user.id)
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data) if data else {}
            # Echo ou processar comandos (ex: subscribe asset)
            if msg.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        pass
    finally:
        ws_manager.disconnect(user.id, websocket)
