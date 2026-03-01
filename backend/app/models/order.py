"""Ordem executada na corretora."""
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, Float, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    broker_connection_id: Mapped[int] = mapped_column(ForeignKey("broker_connections.id", ondelete="CASCADE"), nullable=False)
    broker_order_id: Mapped[str] = mapped_column(String(128), nullable=True)  # ID na corretora
    action: Mapped[str] = mapped_column(String(16), nullable=False)  # CALL, PUT
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    asset: Mapped[str] = mapped_column(String(32), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="pending")  # pending, executed, failed, cancelled
    result: Mapped[str] = mapped_column(String(16), nullable=True)  # win, loss (após fechamento)
    profit: Mapped[float] = mapped_column(Float, nullable=True)
    strategy_source: Mapped[str] = mapped_column(String(64), nullable=True)  # ai, probabilistic
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="orders")
    broker_connection = relationship("BrokerConnection", back_populates="orders")
