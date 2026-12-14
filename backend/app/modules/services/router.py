from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_current_user, require_admin
from app.api.schemas import CurrentUser
from app.modules.services.schemas import (
    ActualServicePriceResponse,
    ServiceAdminResponse,
    ServiceCreate,
    ServiceRateCreate,
    ServiceRateFullResponse,
    ServiceRateResponse,
    ServiceRateUpdate,
    ServiceRateUserResponse,
    ServiceResponse,
    ServiceUpdate,
    ServiceUserResponse,
)
from app.modules.services.service import IServiceService

router = APIRouter(prefix="/services", tags=["Услуги, тарифы и прейскурант"])


@router.get("/", response_model=list[ServiceResponse], summary="Список услуг", description="Возвращает перечень услуг гостиницы с учётом роли пользователя.")
@inject
async def get_services(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IServiceService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> list[ServiceResponse]:
    records = await service.get_all(skip, limit)
    if current_user.role == "admin":
        return [ServiceAdminResponse.model_validate(r) for r in records]
    return [ServiceUserResponse.model_validate(r) for r in records]


@router.get("/pricelist", response_model=list[ActualServicePriceResponse], summary="Актуальный прейскурант услуг", description="Возвращает актуальные цены на услуги из представления базы данных view_actual_services_prices.")
@inject
async def get_services_pricelist(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IServiceService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[ActualServicePriceResponse]:
    return await service.get_pricelist(skip, limit)


@router.get("/rates", response_model=list[ServiceRateFullResponse], summary="Список тарифов на услуги", description="Возвращает тарифы на услуги с пагинацией. Администратор видит служебные коды, сотрудник — название услуги, период и цену.")
@inject
async def get_service_rates(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IServiceService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> list[ServiceRateFullResponse]:
    records = await service.get_rates(skip, limit)
    if current_user.role == "admin":
        return [ServiceRateResponse.model_validate(r) for r in records]
    return [
        ServiceRateUserResponse(
            service_name=r.service.name,
            start_date=r.start_date,
            end_date=r.end_date,
            price=r.price,
        )
        for r in records
    ]


@router.get("/{service_id}", response_model=ServiceResponse, summary="Карточка услуги", description="Возвращает услугу по идентификатору с учётом роли пользователя.")
@inject
async def get_service_by_id(
    service_id: int,
    service: FromDishka[IServiceService] = None,
    current_user: CurrentUser = Depends(get_current_user),
) -> ServiceResponse:
    record = await service.get_by_id(service_id)
    if current_user.role == "admin":
        return ServiceAdminResponse.model_validate(record)
    return ServiceUserResponse.model_validate(record)


@router.post("/create", response_model=ServiceAdminResponse, status_code=status.HTTP_201_CREATED, summary="Создание услуги (администратор)", description="Добавляет новую услугу в перечень услуг.")
@inject
async def create_service(
    data: ServiceCreate,
    service: FromDishka[IServiceService] = None,
    _: CurrentUser = Depends(require_admin),
) -> ServiceAdminResponse:
    record = await service.create(data)
    return ServiceAdminResponse.model_validate(record)


@router.patch("/{service_id}", response_model=ServiceAdminResponse, summary="Редактирование услуги (администратор)", description="Обновляет название или единицу измерения услуги.")
@inject
async def update_service(
    service_id: int,
    data: ServiceUpdate,
    service: FromDishka[IServiceService] = None,
    _: CurrentUser = Depends(require_admin),
) -> ServiceAdminResponse:
    record = await service.update(service_id, data)
    return ServiceAdminResponse.model_validate(record)


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление услуги (администратор)", description="Удаляет услугу и её тарифы. Если услуга уже оказана гостям, удаление блокируется базой данных.")
@inject
async def delete_service(
    service_id: int,
    service: FromDishka[IServiceService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete(service_id)


@router.post("/rates/create", response_model=ServiceRateResponse, status_code=status.HTTP_201_CREATED, summary="Создание тарифа на услугу (администратор)", description="Добавляет тариф на услугу. Дата начала должна быть раньше даты окончания.")
@inject
async def create_service_rate(
    data: ServiceRateCreate,
    service: FromDishka[IServiceService] = None,
    _: CurrentUser = Depends(require_admin),
) -> ServiceRateResponse:
    record = await service.create_rate(data)
    return ServiceRateResponse.model_validate(record)


@router.patch("/rates/{rate_id}", response_model=ServiceRateResponse, summary="Редактирование тарифа на услугу (администратор)", description="Обновляет период действия или цену тарифа на услугу.")
@inject
async def update_service_rate(
    rate_id: int,
    data: ServiceRateUpdate,
    service: FromDishka[IServiceService] = None,
    _: CurrentUser = Depends(require_admin),
) -> ServiceRateResponse:
    record = await service.update_rate(rate_id, data)
    return ServiceRateResponse.model_validate(record)


@router.delete("/rates/{rate_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление тарифа на услугу (администратор)", description="Удаляет выбранный тариф на услугу.")
@inject
async def delete_service_rate(
    rate_id: int,
    service: FromDishka[IServiceService] = None,
    _: CurrentUser = Depends(require_admin),
) -> None:
    await service.delete_rate(rate_id)
