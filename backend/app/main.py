import logging
from contextlib import asynccontextmanager

from dishka import AsyncContainer
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.api.v1 import router as api_v1_router
from app.core.config import settings
from app.core.di import container as prod_container
from app.core.exceptions import BaseDomainException
from app.db.base import engine
from app.db.seed import ensure_default_admin

logger = logging.getLogger(__name__)

_VALIDATION_MESSAGES = {
    "missing": "Поле обязательно для заполнения",
    "string_too_short": "Слишком короткое значение",
    "string_too_long": "Слишком длинное значение",
    "string_pattern_mismatch": "Значение не соответствует допустимому формату",
    "email_address": "Некорректный адрес электронной почты",
    "int_parsing": "Значение должно быть целым числом",
    "int_from_float": "Значение должно быть целым числом",
    "date_parsing": "Некорректный формат даты (ожидается ГГГГ-ММ-ДД)",
    "datetime_parsing": "Некорректный формат даты и времени",
    "greater_than_equal": "Значение меньше допустимого минимума",
    "greater_than": "Значение должно быть больше допустимого минимума",
    "less_than_equal": "Значение больше допустимого максимума",
    "less_than": "Значение должно быть меньше допустимого максимума",
    "literal_error": "Недопустимое значение",
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Инициализация подключений и создание администратора по умолчанию при старте."""
    container: AsyncContainer = app.state.dishka_container
    try:
        await container.get(Redis)
        session_maker = await container.get(async_sessionmaker[AsyncSession])
        await ensure_default_admin(session_maker, settings)
    except DBAPIError:
        logger.warning("Таблица пользователей ещё не создана: сначала выполните миграции Alembic")
    yield
    await engine.dispose()


def create_app(container: AsyncContainer | None = None) -> FastAPI:
    """Фабрика приложения FastAPI."""
    app = FastAPI(
        title=settings.app_name,
        description="REST API системы управления гостиничным комплексом: бронирования, проживания, услуги и отчёты.",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(api_v1_router, prefix=settings.api_v1_prefix)
    register_health_endpoints(app)
    setup_dishka(container or prod_container, app)

    return app


def register_health_endpoints(app: FastAPI) -> None:
    @app.get("/", summary="Корневой маршрут", tags=["Служебные"])
    async def root() -> dict:
        return {"message": "API Гостиничной системы", "version": "0.1.0", "status": "работает"}

    @app.get("/health", summary="Проверка состояния сервиса", tags=["Служебные"])
    async def health() -> dict:
        return {"status": "исправен", "service": "hotel-backend"}

    @app.get("/ping", summary="Проверка доступности", tags=["Служебные"])
    async def ping() -> dict:
        return {"pong": True}


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(BaseDomainException)
    async def domain_exception_handler(request: Request, exc: BaseDomainException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
            headers=exc.headers or {},
        )

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
        error_text = str(exc).lower()
        if "users" in error_text and "email" in error_text:
            detail = "Пользователь с такой почтой уже существует"
        elif "users" in error_text and "username" in error_text:
            detail = "Пользователь с таким именем уже существует"
        elif "foreign key" in error_text and ("fk_bookings_client" in error_text or "fk_stays_client" in error_text):
            detail = "Нельзя удалить клиента: у него есть записи о бронированиях или проживаниях"
        elif "foreign key" in error_text:
            detail = "Операция невозможна: запись связана с другими данными в базе"
        elif "violates check option" in error_text:
            detail = "Нарушено условие проверки представления (WITH CHECK OPTION): значения полей не соответствуют допустимым критериям"
        else:
            detail = "Запись с таким значением уже существует или нарушает ограничение целостности"
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": detail})

    @app.exception_handler(DBAPIError)
    async def dbapi_error_handler(request: Request, exc: DBAPIError) -> JSONResponse:
        orig = getattr(exc, "orig", None)
        if getattr(orig, "sqlstate", None) == "P0001":
            message = str(
                getattr(orig, "message", None)
                or (orig.args[0] if orig and orig.args else None)
                or "Операция отклонена бизнес-правилом базы данных"
            )
            if message.startswith("<class ") and ">: " in message:
                message = message.split(">: ", 1)[1]
            return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"detail": message})
        if getattr(orig, "sqlstate", None) == "44000" or "violates check option" in str(exc).lower():
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content={
                    "detail": "Нарушено условие проверки представления (WITH CHECK OPTION): значения полей не соответствуют допустимым критериям"
                },
            )
        logger.exception("Непредвиденная ошибка базы данных")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Внутренняя ошибка базы данных"},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        messages: list[str] = []
        for err in exc.errors():
            loc = [str(part) for part in err.get("loc", ()) if part != "body"]
            field = ".".join(loc) or "данные"
            err_type = err.get("type", "")
            msg = err.get("msg", "")
            if msg.startswith("Value error, "):
                messages.append(f"{field}: {msg.removeprefix('Value error, ')}")
            else:
                messages.append(f"{field}: {_VALIDATION_MESSAGES.get(err_type, 'Некорректное значение')}")
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": "; ".join(messages)},
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Непредвиденная ошибка сервера")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Внутренняя ошибка сервера"},
        )


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
