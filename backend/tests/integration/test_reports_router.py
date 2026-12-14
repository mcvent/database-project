from datetime import date, timedelta

from httpx import AsyncClient
from sqlalchemy import text


class TestStoredFunctionReports:
    """Проверка экранных отчётов на основе всех пяти хранимых функций темы 7."""

    async def test_stay_total_cost(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/reports/stay-cost/1")
        assert response.status_code == 200
        data = response.json()
        assert data["stay_id"] == 1
        assert float(data["total_cost"]) == 63250.00

    async def test_stay_total_cost_not_found(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/reports/stay-cost/99999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Проживание с идентификатором 99999 не найдено"

    async def test_stay_invoice(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/reports/stay-invoice/1")
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 2
        by_name = {item["service_name"]: item for item in items}
        assert float(by_name["Завтрак"]["total"]) == 2500.00
        assert float(by_name["Трансфер"]["total"]) == 750.00

    async def test_client_category_default_and_custom_thresholds(self, user_client: AsyncClient):
        vip_resp = await user_client.get("/api/v1/reports/client-category/1")
        assert vip_resp.status_code == 200
        assert vip_resp.json()["category"] == "VIP"

        standard_resp = await user_client.get("/api/v1/reports/client-category/4")
        assert standard_resp.status_code == 200
        assert standard_resp.json()["category"] == "Standard"

        gold_resp = await user_client.get(
            "/api/v1/reports/client-category/1?vip_threshold=10&gold_threshold=4"
        )
        assert gold_resp.status_code == 200
        assert gold_resp.json()["category"] == "Gold"

        invalid_resp = await user_client.get(
            "/api/v1/reports/client-category/1?vip_threshold=2&gold_threshold=3"
        )
        assert invalid_resp.status_code == 400

    async def test_available_rooms_excludes_occupied(self, user_client: AsyncClient):
        today = date.today()
        response = await user_client.get(
            f"/api/v1/reports/available-rooms?hotel_id=1&check_in={today.isoformat()}&check_out={(today + timedelta(days=2)).isoformat()}"
        )
        assert response.status_code == 200
        room_numbers = {item["room_number"] for item in response.json()}
        assert "103" not in room_numbers
        assert {"101", "102", "104"} <= room_numbers

        free_resp = await user_client.get(
            f"/api/v1/reports/available-rooms?hotel_id=1&check_in={(today + timedelta(days=30)).isoformat()}&check_out={(today + timedelta(days=32)).isoformat()}"
        )
        assert free_resp.status_code == 200
        assert {item["room_number"] for item in free_resp.json()} == {"101", "102", "103", "104"}

        invalid_dates = await user_client.get(
            f"/api/v1/reports/available-rooms?hotel_id=1&check_in={(today + timedelta(days=5)).isoformat()}&check_out={today.isoformat()}"
        )
        assert invalid_dates.status_code == 400

    async def test_accrue_bonuses_requires_admin_and_commits(
        self, admin_client: AsyncClient, db_transaction
    ):
        response = await admin_client.post(
            "/api/v1/reports/accrue-bonuses",
            json={"percent": 3},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total_accrued_points"] == 12225
        assert float(data["percent"]) == 3

        bonus_count = (
            await db_transaction.execute(text("SELECT COUNT(*) FROM client_bonuses"))
        ).scalar_one()
        assert bonus_count > 0

    async def test_user_cannot_accrue_bonuses_or_refresh_mat_view(self, user_client: AsyncClient):
        bonus_resp = await user_client.post(
            "/api/v1/reports/accrue-bonuses",
            json={"percent": 3},
        )
        assert bonus_resp.status_code == 403
        assert bonus_resp.json()["detail"] == "Недостаточно прав для выполнения операции"

        refresh_resp = await user_client.post("/api/v1/reports/hotel-load/refresh")
        assert refresh_resp.status_code == 403


class TestViewReports:
    """Проверка отчётов по представлению текущих гостей и материализованному представлению загрузки."""

    async def test_current_guests_report(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/reports/current-guests")
        assert response.status_code == 200
        guests = response.json()
        assert len(guests) >= 2
        room_numbers = {g["room_number"] for g in guests}
        assert {"103", "201"} <= room_numbers

    async def test_hotel_load_report_and_admin_refresh(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/reports/hotel-load")
        assert response.status_code == 200
        rows = response.json()
        assert len(rows) >= 6
        assert {"hotel_name", "room_type_name", "total_stays", "avg_days", "total_days"} <= set(rows[0].keys())
