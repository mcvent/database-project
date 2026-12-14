from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.modules.bookings.models import Booking  # noqa: F401 — регистрация таблицы bookings для внешнего ключа


class Stay(Base):
    """Проживание гостя (заселение и выселение)."""

    __tablename__ = "stays"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id", ondelete="RESTRICT"), nullable=False
    )
    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id", ondelete="RESTRICT"), nullable=False
    )
    booking_id: Mapped[int | None] = mapped_column(
        ForeignKey("bookings.id", ondelete="SET NULL"), unique=True, nullable=True
    )
    actual_check_in: Mapped[date] = mapped_column(Date, nullable=False)
    actual_check_out: Mapped[date | None] = mapped_column(Date, nullable=True)
    days_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    guests_count: Mapped[int | None] = mapped_column(Integer, nullable=True)

    provided_services: Mapped[list["ProvidedService"]] = relationship(
        "ProvidedService", back_populates="stay", lazy="raise"
    )
    payments: Mapped[list["Payment"]] = relationship(
        "Payment", back_populates="stay", lazy="raise"
    )

    def __repr__(self) -> str:
        return f"<Stay(id={self.id}, client_id={self.client_id}, room_id={self.room_id})>"


class ProvidedService(Base):
    """Услуга, оказанная гостю в рамках проживания."""

    __tablename__ = "provided_services"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    stay_id: Mapped[int] = mapped_column(
        ForeignKey("stays.id", ondelete="CASCADE"), nullable=False
    )
    service_id: Mapped[int] = mapped_column(
        ForeignKey("services.id", ondelete="RESTRICT"), nullable=False
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    date: Mapped[date | None] = mapped_column(Date, nullable=True)

    stay: Mapped["Stay"] = relationship("Stay", back_populates="provided_services", lazy="raise")

    def __repr__(self) -> str:
        return f"<ProvidedService(id={self.id}, stay_id={self.stay_id}, service_id={self.service_id})>"


class Payment(Base):
    """Платёж по проживанию или предоплата/возврат по бронированию."""

    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    stay_id: Mapped[int | None] = mapped_column(
        ForeignKey("stays.id", ondelete="RESTRICT"), nullable=True
    )
    booking_id: Mapped[int | None] = mapped_column(
        ForeignKey("bookings.id", ondelete="CASCADE"), nullable=True
    )
    payment_type_id: Mapped[int] = mapped_column(
        ForeignKey("payment_types.id", ondelete="RESTRICT"), nullable=False
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    date: Mapped[date | None] = mapped_column(Date, nullable=True)

    stay: Mapped["Stay"] = relationship("Stay", back_populates="payments", lazy="raise")

    def __repr__(self) -> str:
        return f"<Payment(id={self.id}, stay_id={self.stay_id}, amount={self.amount})>"
