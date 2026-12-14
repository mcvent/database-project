from datetime import date
from decimal import Decimal

from sqlalchemy import Column, Date, ForeignKey, Integer, MetaData, Numeric, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Service(Base):
    """Услуга гостиницы."""

    __tablename__ = "services"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    unit: Mapped[str | None] = mapped_column(String(50), nullable=True)

    service_rates: Mapped[list["ServiceRate"]] = relationship(
        "ServiceRate", back_populates="service", lazy="raise"
    )

    def __repr__(self) -> str:
        return f"<Service(id={self.id}, name={self.name})>"


class ServiceRate(Base):
    """Тариф на услугу за период действия."""

    __tablename__ = "service_rates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    service_id: Mapped[int] = mapped_column(
        ForeignKey("services.id", ondelete="CASCADE"), nullable=False
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(7, 2), nullable=False)

    service: Mapped["Service"] = relationship(
        "Service", back_populates="service_rates", lazy="raise"
    )

    def __repr__(self) -> str:
        return f"<ServiceRate(id={self.id}, service_id={self.service_id}, price={self.price})>"


actual_services_prices_view = Table(
    "view_actual_services_prices",
    MetaData(),
    Column("service_name", String(255)),
    Column("unit_of_measure", String(50)),
    Column("current_price", Numeric(7, 2)),
)
