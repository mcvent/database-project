from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Booking(Base):
    """Бронирование номера клиентом."""

    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id", ondelete="RESTRICT"), nullable=False
    )
    room_type_id: Mapped[int] = mapped_column(
        ForeignKey("room_types.id", ondelete="RESTRICT"), nullable=False
    )
    status_id: Mapped[int] = mapped_column(
        ForeignKey("booking_statuses.id", ondelete="RESTRICT"), nullable=False
    )
    employee_id: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", ondelete="SET NULL"), nullable=True
    )
    booking_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    check_in_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    check_out_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    guests_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    prepayment: Mapped[Decimal | None] = mapped_column(Numeric(9, 2), nullable=True)

    def __repr__(self) -> str:
        return f"<Booking(id={self.id}, client_id={self.client_id}, status_id={self.status_id})>"
