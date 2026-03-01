"""Gerencia conexões WebSocket por usuário (envio de velas e sinais)."""
import json
from typing import Dict, Set, Optional
from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self._connections: Dict[int, Set[WebSocket]] = {}  # user_id -> set of websockets

    async def connect(self, websocket: WebSocket, user_id: int):
        if user_id not in self._connections:
            self._connections[user_id] = set()
        self._connections[user_id].add(websocket)

    def disconnect(self, user_id: int, websocket: Optional[WebSocket] = None):
        if user_id not in self._connections:
            return
        if websocket:
            self._connections[user_id].discard(websocket)
        else:
            self._connections[user_id].clear()
        if not self._connections[user_id]:
            del self._connections[user_id]

    async def send_candles(self, user_id: int, data: dict):
        if user_id not in self._connections:
            return
        msg = json.dumps({"type": "candles", "data": data})
        dead = set()
        for ws in self._connections[user_id]:
            try:
                await ws.send_text(msg)
            except Exception:
                dead.add(ws)
        for ws in dead:
            self._connections[user_id].discard(ws)

    async def send_signal(self, user_id: int, signal: dict):
        if user_id not in self._connections:
            return
        msg = json.dumps({"type": "signal", "data": signal})
        dead = set()
        for ws in self._connections[user_id]:
            try:
                await ws.send_text(msg)
            except Exception:
                dead.add(ws)
        for ws in dead:
            self._connections[user_id].discard(ws)


ws_manager = ConnectionManager()
