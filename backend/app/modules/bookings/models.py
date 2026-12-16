from datetime import date
from decimal import Decimal

from sqlalchemy import Column, Date, ForeignKey, Integer, MetaData, Numeric, String, Table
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


new_booking_view = Table(
    "view_new_booking",
    MetaData(),
    Column("booking_id", Integer),
    Column("client_passport", String(50)),
    Column("room_type_id", Integer),
    Column("status_id", Integer),
    Column("employee_id", Integer),
    Column("check_in_date", Date),
    Column("check_out_date", Date),
    Column("guests_count", Integer),
    Column("prepayment", Numeric(9, 2)),
)

active_bookings_view = Table(
    "view_active_bookings",
    MetaData(),
    Column("id", Integer),
    Column("client_id", Integer),
    Column("status_id", Integer),
    Column("guests_count", Integer),
    Column("prepayment", Numeric(9, 2)),
)

local_2_guests_view = Table(
    "view_local_2_guests",
    MetaData(),
    Column("id", Integer),
    Column("client_id", Integer),
    Column("room_type_id", Integer),
    Column("status_id", Integer),
    Column("employee_id", Integer),
    Column("guests_count", Integer),
    Column("prepayment", Numeric(9, 2)),
    Column("check_in_date", Date),
    Column("check_out_date", Date),
)
