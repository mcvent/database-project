from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class RoomType(Base):
    """Тип номера в конкретной гостинице."""

    __tablename__ = "room_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    hotel_id: Mapped[int] = mapped_column(
        ForeignKey("hotels.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    hotel: Mapped["Hotel"] = relationship(
        "Hotel", back_populates="room_types", lazy="raise"
    )
    rooms: Mapped[list["Room"]] = relationship(
        "Room", back_populates="room_type", lazy="raise", order_by="Room.room_number"
    )
    room_rates: Mapped[list["RoomRate"]] = relationship(
        "RoomRate", back_populates="room_type", lazy="raise", order_by="RoomRate.start_date"
    )

    def __repr__(self) -> str:
        return f"<RoomType(id={self.id}, hotel_id={self.hotel_id}, name={self.name})>"


class RoomRate(Base):
    """Тариф на проживание для типа номера за период действия."""

    __tablename__ = "room_rates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    room_type_id: Mapped[int] = mapped_column(
        ForeignKey("room_types.id", ondelete="CASCADE"), nullable=False
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    price_per_night: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)

    room_type: Mapped["RoomType"] = relationship(
        "RoomType", back_populates="room_rates", lazy="raise"
    )

    def __repr__(self) -> str:
        return f"<RoomRate(id={self.id}, room_type_id={self.room_type_id}, price={self.price_per_night})>"
