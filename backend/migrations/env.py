import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.core.config import settings
from app.db.base import Base
from app.modules.bookings.models import Booking  # noqa: F401 — регистрация модели в метаданных
from app.modules.clients.models import Client  # noqa: F401 — регистрация модели в метаданных
from app.modules.dictionaries.models import (  # noqa: F401 — регистрация модели в метаданных
    BookingStatus,
    PaymentType,
    Position,
)
from app.modules.hotels.models import Hotel  # noqa: F401 — регистрация модели в метаданных
from app.modules.employees.models import Employee  # noqa: F401 — регистрация модели в метаданных
from app.modules.room_types.models import RoomRate, RoomType  # noqa: F401 — регистрация модели в метаданных
from app.modules.rooms.models import Room  # noqa: F401 — регистрация модели в метаданных
from app.modules.search.models import Review  # noqa: F401 — регистрация модели в метаданных
from app.modules.services.models import Service, ServiceRate  # noqa: F401 — регистрация модели в метаданных
from app.modules.stays.models import Payment, ProvidedService, Stay  # noqa: F401 — регистрация модели в метаданных
from app.modules.users.models import User  # noqa: F401 — регистрация модели в метаданных

config = context.config
config.set_main_option("sqlalchemy.url", settings.database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Запуск миграций в автономном режиме без подключения к БД."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection) -> None:
    """Выполняет миграции внутри синхронного контекста соединения."""
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Запуск миграций через асинхронный движок SQLAlchemy."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
