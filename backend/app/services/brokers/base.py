"""Interface base do adapter de corretora."""
from abc import ABC, abstractmethod
from typing import Any, Optional


class BaseBrokerAdapter(ABC):
    """Cada corretora implementa: autenticação, WebSocket de preços, execução de ordens, saldo, histórico."""

    slug: str
    name: str

    @abstractmethod
    async def connect(self, username: str, password: str) -> dict[str, Any]:
        """
        Autentica na corretora. Retorna:
        {"success": True, "session_token": "...", "balance": float} ou {"success": False, "message": "..."}
        """
        pass

    @abstractmethod
    async def get_balance(self, session_token: str) -> Optional[float]:
        pass

    @abstractmethod
    async def place_order(
        self,
        session_token: str,
        action: str,
        amount: float,
        asset: Optional[str] = None,
    ) -> dict[str, Any]:
        """Retorna {"success": True, "order_id": "...", "status": "executed"} ou erro."""
        pass

    async def subscribe_candles(self, session_token: str, asset: str, callback) -> None:
        """WebSocket: receber velas em tempo real. Implementação opcional por adapter."""
        pass
