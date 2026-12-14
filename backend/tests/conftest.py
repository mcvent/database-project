from contextvars import ContextVar
from typing import AsyncGenerator

import pytest
from dishka import Provider, Scope, provide, make_async_container
from dishka.integrations.fastapi import FastapiProvider
from httpx import ASGITransport, AsyncClient
from redis.asyncio import Redis as AsyncRedis
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, AsyncSession, create_async_engine

from app.api.deps import get_current_user
from app.api.schemas import CurrentUser
from app.core.config import Settings, settings
from app.core.security import get_password_hash
from app.main import create_app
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
from tests.constants import TEST_PASSWORD
from tests.factories import UserFactory

_test_connection: ContextVar[AsyncConnection | None] = ContextVar("_test_connection", default=None)


class TestDatabaseProvider(Provider):
    """Подменяет движок БД на тестовый и привязывает сессии к текущей транзакции."""

    def __init__(self, test_database_url: str):
        super().__init__()
        self.engine = create_async_engine(test_database_url, echo=False)

    @provide(scope=Scope.APP)
    def get_settings(self) -> Settings:
        return settings

    @provide(scope=Scope.APP)
    def get_engine(self) -> AsyncEngine:
        return self.engine

    @provide(scope=Scope.REQUEST)
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        conn = _test_connection.get()
        if conn is None:
            raise RuntimeError("Тестовое соединение не установлено: используйте фикстуру db_transaction")
        session = AsyncSession(
            bind=conn,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )
        try:
            yield session
        finally:
            await session.close()


class TestRedisProvider(Provider):
    @provide(scope=Scope.APP)
    async def get_redis(self) -> AsyncGenerator[AsyncRedis, None]:
        base_url = settings.redis_url.rsplit("/", 1)[0]
        url = settings.test_redis_url or f"{base_url}/1"
        client = AsyncRedis.from_url(url, decode_responses=True)
        try:
            yield client
        finally:
            await client.aclose()


@pytest.fixture(scope="session")
def test_db_provider():
    return TestDatabaseProvider(settings.test_database_url or settings.database_url)


@pytest.fixture(scope="session")
async def test_container(test_db_provider):
    container = make_async_container(
        test_db_provider,
        TestRedisProvider(),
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
    yield container
    await container.close()
    await test_db_provider.engine.dispose()


@pytest.fixture
async def db_transaction(test_db_provider):
    async with test_db_provider.engine.connect() as conn:
        trans = await conn.begin()
        token = _test_connection.set(conn)
        try:
            yield conn
        finally:
            _test_connection.reset(token)
            await trans.rollback()


@pytest.fixture
def test_app(test_container, db_transaction):
    return create_app(test_container)


@pytest.fixture
async def async_client(test_app):
    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        yield client


@pytest.fixture
async def seeded_user(db_transaction):
    session = AsyncSession(bind=db_transaction, expire_on_commit=False, join_transaction_mode="create_savepoint")
    UserFactory._session = session
    try:
        user = await UserFactory.create(
            email="user@hotel.ru",
            username="receptionist",
            password_hash=get_password_hash(TEST_PASSWORD),
            role="user",
        )
        yield user
    finally:
        UserFactory._session = None
        await session.close()


@pytest.fixture
async def seeded_admin(db_transaction):
    session = AsyncSession(bind=db_transaction, expire_on_commit=False, join_transaction_mode="create_savepoint")
    UserFactory._session = session
    try:
        admin = await UserFactory.create(
            email="chief@hotel.ru",
            username="chief_admin",
            password_hash=get_password_hash(TEST_PASSWORD),
            role="admin",
        )
        yield admin
    finally:
        UserFactory._session = None
        await session.close()


@pytest.fixture
def admin_client(test_app, async_client, seeded_admin, _clear_redis):
    now_user = CurrentUser(
        id=seeded_admin.id,
        email=seeded_admin.email,
        username=seeded_admin.username,
        role=seeded_admin.role,
        name=seeded_admin.name,
        is_active=seeded_admin.is_active,
        created_at=seeded_admin.created_at,
        updated_at=seeded_admin.updated_at,
    )
    test_app.dependency_overrides[get_current_user] = lambda: now_user
    return async_client


@pytest.fixture
def user_client(test_app, async_client, seeded_user, _clear_redis):
    now_user = CurrentUser(
        id=seeded_user.id,
        email=seeded_user.email,
        username=seeded_user.username,
        role=seeded_user.role,
        name=seeded_user.name,
        is_active=seeded_user.is_active,
        created_at=seeded_user.created_at,
        updated_at=seeded_user.updated_at,
    )
    test_app.dependency_overrides[get_current_user] = lambda: now_user
    return async_client


@pytest.fixture
async def _clear_redis(test_container):
    yield
    async with test_container() as req:
        redis = await req.get(AsyncRedis)
        await redis.flushdb()
