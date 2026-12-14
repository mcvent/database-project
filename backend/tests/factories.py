from typing import Any, ClassVar

from factory import Factory, Faker, LazyAttribute
from sqlalchemy.ext.asyncio import AsyncSession
from uuid_extension import uuid7

from app.core.security import get_password_hash
from app.modules.users.models import User


class BaseAsyncFactory(Factory):
    """Базовая фабрика моделей SQLAlchemy с асинхронной сессией."""

    _session: ClassVar[AsyncSession | None] = None

    class Meta:
        abstract = True

    @classmethod
    async def _create(cls, model_class: type, *args: Any, **kwargs: Any) -> Any:
        session = cls._session
        if session is None:
            raise RuntimeError(
                f"Для {cls.__name__} не установлена сессия. "
                f"Установите {cls.__name__}._session = session в фикстуре."
            )
        instance = model_class(*args, **kwargs)
        session.add(instance)
        await session.flush()
        return instance


class UserFactory(BaseAsyncFactory):
    class Meta:
        model = User

    id = LazyAttribute(lambda _: uuid7())
    email = Faker("email")
    username = Faker("user_name")
    password_hash = LazyAttribute(lambda _: get_password_hash("TestPass123!"))
    role = "user"
    name = Faker("name")
    is_active = True
