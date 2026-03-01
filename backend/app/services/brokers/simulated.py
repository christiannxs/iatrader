"""Adapter simulado para qualquer corretora (desenvolvimento/demo)."""
import random
from typing import Optional
from app.services.brokers.base import BaseBrokerAdapter


class SimulatedBrokerAdapter(BaseBrokerAdapter):
    """Simula autenticação e ordens para todas as corretoras quando BROKER_SIMULATION=True."""

    def __init__(self, slug: str, name: str):
        self.slug = slug
        self.name = name

    async def connect(self, username: str, password: str) -> dict:
        if not username or not password:
            return {"success": False, "message": "Usuário e senha obrigatórios"}
        # Simula token e saldo
        token = f"SIM_{self.slug}_{random.randint(10000, 99999)}"
        balance = round(random.uniform(100, 5000), 2)
        return {
            "success": True,
            "session_token": token,
            "balance": balance,
        }

    async def get_balance(self, session_token: str) -> Optional[float]:
        if not session_token.startswith("SIM_"):
            return None
        return round(random.uniform(100, 5000), 2)

    async def place_order(
        self,
        session_token: str,
        action: str,
        amount: float,
        asset: Optional[str] = None,
    ) -> dict:
        if not session_token.startswith("SIM_"):
            return {"success": False, "message": "Sessão inválida"}
        order_id = f"ORDER_{self.slug}_{random.randint(100000, 999999)}"
        return {
            "success": True,
            "order_id": order_id,
            "status": "executed",
        }
