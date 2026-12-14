from typing import AsyncIterable

from dishka import Provider, Scope, make_async_container, provide
from dishka.integrations.fastapi import FastapiProvider
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.core.config import Settings, settings
from app.core.redis import RedisProvider
from app.db.base import engine
from app.modules.auth.provider import AuthProvider
from app.modules.bookings.provider import BookingsProvider
from app.modules.clients.provider import ClientsProvider
from app.modules.dictionaries.provider import DictionariesProvider
from app.modules.hotels.provider import HotelsProvider
from app.modules.reports.provider import ReportsProvider
from app.modules.room_types.provider import RoomTypesProvider
from app.modules.rooms.provider import RoomsProvider
from app.modules.search.provider import SearchProvider
from app.modules.services.provider import ServicesProvider
from app.modules.stays.provider import StaysProvider
from app.modules.users.provider import UsersProvider


class CoreProvider(Provider):
    """Провайдер уровня приложения: настройки и движок БД."""

    @provide(scope=Scope.APP)
    def get_settings(self) -> Settings:
        return settings

    @provide(scope=Scope.APP)
    def get_engine(self) -> AsyncEngine:
        return engine


class DatabaseProvider(Provider):
    """Провайдер сессий БД: новая сессия на каждый HTTP-запрос."""

    @provide(scope=Scope.APP)
    def get_session_maker(self, async_engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
        return async_sessionmaker(
            async_engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )

    @provide(scope=Scope.REQUEST)
    async def get_session(self, session_maker: async_sessionmaker[AsyncSession]) -> AsyncIterable[AsyncSession]:
        async with session_maker() as session:
            yield session


container = make_async_container(
    CoreProvider(),
    DatabaseProvider(),
    RedisProvider(),
    FastapiProvider(),
    UsersProvider(),
    AuthProvider(),
    HotelsProvider(),
    DictionariesProvider(),
    RoomTypesProvider(),
    ServicesProvider(),
    RoomsProvider(),
    ClientsProvider(),
    StaysProvider(),
    ReportsProvider(),
    BookingsProvider(),
    SearchProvider(),
)
