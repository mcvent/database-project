from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, status, Request

from app.modules.auth.schemas import LoginRequest, RefreshRequest, TokenResponse
from app.modules.auth.service import IAuthService

router = APIRouter(prefix="/auth", tags=["Авторизация"])


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Вход в систему",
    description="Аутентифицирует пользователя по почте или логину и возвращает пару JWT-токенов.",
)
@inject
async def login(
    request: Request,
    data: LoginRequest,
    service: FromDishka[IAuthService] = None,
) -> TokenResponse:
    client_ip = request.client.host if request.client else "unknown"
    return TokenResponse(**await service.login(data.email_or_username, data.password, client_ip))


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Обновление токенов",
    description="Выполняет ротацию refresh-токена: старый аннулируется, выдаётся новая пара токенов.",
)
@inject
async def refresh(
    data: RefreshRequest,
    service: FromDishka[IAuthService] = None,
) -> TokenResponse:
    return TokenResponse(**await service.refresh(data.refresh_token))


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Выход из системы",
    description="Инвалидирует refresh-токен в Redis. Повторное обновление по нему будет отклонено.",
)
@inject
async def logout(
    data: RefreshRequest,
    service: FromDishka[IAuthService] = None,
) -> None:
    await service.logout(data.refresh_token)
