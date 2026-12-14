from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.api.deps import require_admin
from app.api.schemas import CurrentUser
from app.core.exceptions import PermissionDeniedException


def make_current_user(role: str) -> CurrentUser:
    now = datetime.now(timezone.utc)
    return CurrentUser(
        id=uuid4(),
        email="test@hotel.ru",
        username="tester",
        role=role,
        is_active=True,
        created_at=now,
        updated_at=now,
    )


async def test_require_admin_allows_admin():
    user = make_current_user("admin")
    assert await require_admin(user) is user


async def test_require_admin_rejects_regular_user():
    user = make_current_user("user")
    with pytest.raises(PermissionDeniedException) as exc_info:
        await require_admin(user)
    assert exc_info.value.detail == "Недостаточно прав для выполнения операции"
