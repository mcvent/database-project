from decimal import Decimal

from sqlalchemy import ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Room(Base):
    """Физический номер гостиницы."""

    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    room_type_id: Mapped[int] = mapped_column(
        ForeignKey("room_types.id", ondelete="RESTRICT"), nullable=False
    )
    room_number: Mapped[str] = mapped_column(String(20), nullable=False)
    floor: Mapped[int | None] = mapped_column(Integer, nullable=True)
    capacity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    area: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)

    room_type: Mapped["RoomType"] = relationship(
        "RoomType", back_populates="rooms", lazy="raise"
    )

    def __repr__(self) -> str:
        return f"<Room(id={self.id}, room_number={self.room_number}, capacity={self.capacity})>"
