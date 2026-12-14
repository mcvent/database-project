from datetime import date
from decimal import Decimal

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Depends, Query

from app.api.deps import get_current_user, require_admin
from app.api.schemas import CurrentUser
from app.modules.reports.schemas import (
    AccrueBonusesRequest,
    AccrueBonusesResponse,
    AvailableRoomItem,
    ClientCategoryResponse,
    CurrentGuestItem,
    HotelLoadItem,
    ReportMessageResponse,
    StayCostResponse,
    StayInvoiceItem,
)
from app.modules.reports.service import IReportService

router = APIRouter(prefix="/reports", tags=["Экранные отчёты и бонусы"])


@router.get(
    "/stay-cost/{stay_id}",
    response_model=StayCostResponse,
    summary="Полная стоимость проживания",
    description="Вызывает хранимую функцию get_stay_total_cost: считает стоимость ночей проживания и всех оказанных услуг по актуальным тарифам.",
)
@inject
async def get_stay_cost(
    stay_id: int,
    service: FromDishka[IReportService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> StayCostResponse:
    total_cost = await service.get_stay_total_cost(stay_id)
    return StayCostResponse(stay_id=stay_id, total_cost=total_cost)


@router.get(
    "/stay-invoice/{stay_id}",
    response_model=list[StayInvoiceItem],
    summary="Детализация счёта за услуги",
    description="Вызывает хранимую функцию get_stay_invoice: возвращает перечень оказанных в рамках проживания услуг с количеством и суммами.",
)
@inject
async def get_stay_invoice(
    stay_id: int,
    service: FromDishka[IReportService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[StayInvoiceItem]:
    return await service.get_stay_invoice(stay_id)


@router.get(
    "/client-category/{client_id}",
    response_model=ClientCategoryResponse,
    summary="Категория лояльности клиента",
    description="Вызывает хранимую функцию get_client_category: определяет категорию VIP, Gold или Standard по количеству завершённых проживаний.",
)
@inject
async def get_client_category(
    client_id: int,
    vip_threshold: int = Query(5, ge=1, description="Порог количества завершённых проживаний для категории VIP"),
    gold_threshold: int = Query(3, ge=1, description="Порог количества завершённых проживаний для категории Gold"),
    service: FromDishka[IReportService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> ClientCategoryResponse:
    category = await service.get_client_category(client_id, vip_threshold, gold_threshold)
    return ClientCategoryResponse(client_id=client_id, category=category)


@router.get(
    "/available-rooms",
    response_model=list[AvailableRoomItem],
    summary="Свободные номера отеля на даты",
    description="Вызывает хранимую функцию get_available_rooms: возвращает свободные на выбранный период номера отеля с актуальной ценой за ночь.",
)
@inject
async def get_available_rooms(
    hotel_id: int = Query(..., gt=0, description="Идентификатор отеля"),
    check_in: date = Query(..., description="Плановая дата заезда"),
    check_out: date = Query(..., description="Плановая дата выезда"),
    service: FromDishka[IReportService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[AvailableRoomItem]:
    return await service.get_available_rooms(hotel_id, check_in, check_out)


@router.post(
    "/accrue-bonuses",
    response_model=AccrueBonusesResponse,
    summary="Начисление бонусных баллов (администратор)",
    description="Вызывает хранимую функцию accrue_bonus_points для массового начисления баллов за завершённые проживания. Фиксирует изменения в базе данных.",
)
@inject
async def accrue_bonuses(
    data: AccrueBonusesRequest,
    service: FromDishka[IReportService] = None,
    _: CurrentUser = Depends(require_admin),
) -> AccrueBonusesResponse:
    total_points = await service.accrue_bonus_points(data.percent)
    return AccrueBonusesResponse(percent=data.percent, total_accrued_points=total_points)


@router.get(
    "/current-guests",
    response_model=list[CurrentGuestItem],
    summary="Список проживающих на текущий момент",
    description="Возвращает гостей, проживающих в отелях на текущую дату, из представления view_current_guests.",
)
@inject
async def get_current_guests(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IReportService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[CurrentGuestItem]:
    return await service.get_current_guests(skip, limit)


@router.get(
    "/hotel-load",
    response_model=list[HotelLoadItem],
    summary="Статистика загрузки отелей",
    description="Возвращает количество проживаний и среднюю длительность по типам номеров из материализованного представления mat_view_hotel_load.",
)
@inject
async def get_hotel_load(
    skip: int = Query(0, ge=0, description="Смещение выборки"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное число записей"),
    service: FromDishka[IReportService] = None,
    _: CurrentUser = Depends(get_current_user),
) -> list[HotelLoadItem]:
    return await service.get_hotel_load(skip, limit)


@router.post(
    "/hotel-load/refresh",
    response_model=ReportMessageResponse,
    summary="Обновление статистики загрузки отелей (администратор)",
    description="Выполняет REFRESH MATERIALIZED VIEW mat_view_hotel_load для пересчёта статистики проживаний.",
)
@inject
async def refresh_hotel_load(
    service: FromDishka[IReportService] = None,
    _: CurrentUser = Depends(require_admin),
) -> ReportMessageResponse:
    await service.refresh_hotel_load()
    return ReportMessageResponse(message="Материализованное представление загрузки отелей успешно обновлено")
