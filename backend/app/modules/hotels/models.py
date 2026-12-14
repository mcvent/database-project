from decimal import Decimal

from sqlalchemy import Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Hotel(Base):
    """Гостиница сети."""

    __tablename__ = "hotels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str | None] = mapped_column(String(200), nullable=True)
    rating: Mapped[Decimal | None] = mapped_column(Numeric(2, 1), nullable=True)
    stars: Mapped[int | None] = mapped_column(Integer, nullable=True)

    room_types: Mapped[list["RoomType"]] = relationship(
        "RoomType", back_populates="hotel", lazy="raise"
    )

    def __repr__(self) -> str:
        return f"<Hotel(id={self.id}, name={self.name})>"
