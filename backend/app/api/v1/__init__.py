from fastapi import APIRouter

from app.modules.auth.router import router as auth_router
from app.modules.bookings.router import router as bookings_router
from app.modules.clients.router import router as clients_router
from app.modules.dictionaries.router import (
    payment_types_router,
    positions_router,
    statuses_router,
)
from app.modules.hotels.router import router as hotels_router
from app.modules.reports.router import router as reports_router
from app.modules.room_types.router import router as room_types_router
from app.modules.rooms.router import router as rooms_router
from app.modules.search.router import router as search_router
from app.modules.services.router import router as services_router
from app.modules.stays.router import (
    payments_router,
    provided_services_router,
    stays_router,
)
from app.modules.users.router import router as users_router

router = APIRouter()
router.include_router(auth_router)
router.include_router(users_router)
router.include_router(hotels_router)
router.include_router(statuses_router)
router.include_router(payment_types_router)
router.include_router(positions_router)
router.include_router(room_types_router)
router.include_router(services_router)
router.include_router(rooms_router)
router.include_router(clients_router)
router.include_router(stays_router)
router.include_router(provided_services_router)
router.include_router(payments_router)
router.include_router(reports_router)
router.include_router(bookings_router)
router.include_router(search_router)
