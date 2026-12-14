import logging

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import Settings
from app.core.security import get_password_hash
from app.modules.users.models import User

logger = logging.getLogger(__name__)


async def ensure_default_admin(
    session_maker: async_sessionmaker[AsyncSession],
    app_settings: Settings,
) -> None:
    """Создаёт администратора по умолчанию при первом старте, если администраторов ещё нет."""
    async with session_maker() as session:
        has_admin = await session.execute(
            select(User.id).where(User.role == "admin").limit(1)
        )
        if has_admin.scalar_one_or_none() is not None:
            return

        conflict = await session.execute(
            select(User).where(
                or_(
                    User.username == app_settings.admin_username,
                    User.email == app_settings.admin_email,
                )
            )
        )
        if conflict.scalar_one_or_none() is not None:
            logger.warning(
                "Не удалось создать администратора по умолчанию: логин %s или почта %s уже заняты",
                app_settings.admin_username,
                app_settings.admin_email,
            )
            return

        admin = User(
            email=app_settings.admin_email,
            username=app_settings.admin_username,
            password_hash=get_password_hash(app_settings.admin_password),
            role="admin",
            name="Администратор",
            is_active=True,
        )
        session.add(admin)
        await session.commit()
        logger.info("Создан администратор по умолчанию с логином '%s'", app_settings.admin_username)
