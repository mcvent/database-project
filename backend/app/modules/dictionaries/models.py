from decimal import Decimal

from sqlalchemy import Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class BookingStatus(Base):
    """Статус бронирования."""

    __tablename__ = "booking_statuses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    def __repr__(self) -> str:
        return f"<BookingStatus(id={self.id}, name={self.name})>"


class PaymentType(Base):
    """Способ оплаты с комиссией."""

    __tablename__ = "payment_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    commision: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)

    def __repr__(self) -> str:
        return f"<PaymentType(id={self.id}, name={self.name})>"


class Position(Base):
    """Должность сотрудника."""

    __tablename__ = "positions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    def __repr__(self) -> str:
        return f"<Position(id={self.id}, name={self.name})>"
