"""Gerencia adapters de corretoras e chamadas de connect."""
from typing import Optional
from app.config import get_settings
from app.schemas.broker import BrokerInfo
from app.services.brokers import BaseBrokerAdapter, SimulatedBrokerAdapter

# Corretoras citadas no escopo
BROKER_LIST = [
    ("polarium", "Polarium"),
    ("broker10", "Broker10"),
    ("vorna", "Vorna"),
    ("quotex", "Quotex"),
    ("binomo", "Binomo"),
    ("stockity", "Stockity"),
]


class BrokerManager:
    def __init__(self):
        self._adapters: dict[str, BaseBrokerAdapter] = {}
        settings = get_settings()
        for slug, name in BROKER_LIST:
            self._adapters[slug] = SimulatedBrokerAdapter(slug=slug, name=name)

    def get_available_brokers(self) -> list[BrokerInfo]:
        return [
            BrokerInfo(slug=slug, name=name, is_available=True)
            for slug, name in BROKER_LIST
        ]

    def is_broker_available(self, broker_slug: str) -> bool:
        return broker_slug in self._adapters

    async def connect(self, broker_slug: str, username: str, password: str) -> dict:
        adapter = self._adapters.get(broker_slug)
        if not adapter:
            return {"success": False, "message": "Corretora não disponível"}
        return await adapter.connect(username=username, password=password)

    async def get_balance(self, broker_slug: str, session_token: str) -> Optional[float]:
        adapter = self._adapters.get(broker_slug)
        if not adapter:
            return None
        return await adapter.get_balance(session_token)

    async def place_order(
        self,
        broker_slug: str,
        session_token: str,
        action: str,
        amount: float,
        asset: Optional[str] = None,
    ) -> dict:
        adapter = self._adapters.get(broker_slug)
        if not adapter:
            return {"success": False, "message": "Corretora não disponível"}
        return await adapter.place_order(session_token, action, amount, asset)


# Singleton
broker_manager = BrokerManager()
