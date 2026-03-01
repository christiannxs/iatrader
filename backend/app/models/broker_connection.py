"""Conexão do usuário com uma corretora."""
from datetime import datetime
from typing import Optional
from sqlalchemy import String, DateTime, ForeignKey, Boolean, Text, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class BrokerConnection(Base):
    __tablename__ = "broker_connections"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    broker_slug: Mapped[str] = mapped_column(String(64), nullable=False)  # polarium, quotex, binomo, etc.
    username: Mapped[str] = mapped_column(String(255), nullable=False)  # email/login na corretora
    # Senha não armazenamos em claro; guardamos token/session após auth
    session_token: Mapped[str] = mapped_column(String(512), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="disconnected")  # connected, disconnected, error
    balance: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # cache do saldo
    last_sync_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    error_message: Mapped[str] = mapped_column(Text, nullable=True)

    user = relationship("User", back_populates="broker_connections")
    orders = relationship("Order", back_populates="broker_connection", cascade="all, delete-orphan")
