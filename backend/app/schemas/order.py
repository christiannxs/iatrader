from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class OrderCreate(BaseModel):
    broker_connection_id: int
    action: str  # CALL, PUT
    amount: float
    asset: Optional[str] = None
    strategy_source: Optional[str] = None  # ai, probabilistic


class OrderResponse(BaseModel):
    id: int
    broker_order_id: Optional[str] = None
    action: str
    amount: float
    asset: Optional[str] = None
    status: str
    result: Optional[str] = None
    profit: Optional[float] = None
    strategy_source: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
