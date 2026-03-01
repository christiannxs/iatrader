from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class BrokerConnectRequest(BaseModel):
    broker_slug: str
    username: str
    password: str


class BrokerInfo(BaseModel):
    slug: str
    name: str
    logo_url: Optional[str] = None
    is_available: bool = True


class BrokerConnectionResponse(BaseModel):
    id: int
    broker_slug: str
    username: str
    status: str
    balance: Optional[float] = None
    last_sync_at: Optional[datetime] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
