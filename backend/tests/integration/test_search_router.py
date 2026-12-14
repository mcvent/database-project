from datetime import date, timedelta

from httpx import AsyncClient


class TestJoinedTablesSearch:
    """Проверка поисковой формы по соединению таблиц предметной области."""

    async def test_search_by_client_name_and_hotel(self, user_client: AsyncClient):
        response = await user_client.get(
            "/api/v1/search/",
            params={"client_name": "Иванов", "hotel_name": "Гранд"},
        )
        assert response.status_code == 200
        items = response.json()
        assert len(items) >= 3
        for item in items:
            assert "Иванов" in item["client_name"]
            assert item["hotel_name"] == "Гранд Отель"

    async def test_search_by_room_number_and_min_payment(self, user_client: AsyncClient):
        response = await user_client.get(
            "/api/v1/search/",
            params={"room_number": "101", "min_payment_amount": 50000},
        )
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 1
        assert items[0]["booking_id"] == 1
        assert items[0]["room_number"] == "101"
        assert float(items[0]["total_paid"]) == 63250.00

        empty_resp = await user_client.get(
            "/api/v1/search/",
            params={"room_number": "101", "min_payment_amount": 100000},
        )
        assert empty_resp.status_code == 200
        assert empty_resp.json() == []

    async def test_search_by_status_and_dates(self, user_client: AsyncClient):
        today = date.today()
        response = await user_client.get(
            "/api/v1/search/",
            params={
                "status_name": "Ожидание",
                "check_in_from": (today + timedelta(days=1)).isoformat(),
            },
        )
        assert response.status_code == 200
        items = response.json()
        assert len(items) >= 3
        for item in items:
            assert item["status_name"] == "Ожидание приезда"
            assert item["check_in_date"] > today.isoformat()

        invalid_resp = await user_client.get(
            "/api/v1/search/",
            params={
                "check_in_from": (today + timedelta(days=10)).isoformat(),
                "check_out_to": today.isoformat(),
            },
        )
        assert invalid_resp.status_code == 400
        assert invalid_resp.json()["detail"] == (
            "Дата начала периода заезда не может быть позже даты окончания периода выезда"
        )


class TestFullTextReviewSearch:
    """Проверка полнотекстового поиска отзывов через GIN-индекс."""

    async def test_search_reviews_by_pool_word(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/search/reviews", params={"query": "бассейн"})
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 3
        assert all("бассейн" in item["text"].lower() for item in items)
        assert all(item["client_name"] for item in items)

    async def test_search_reviews_stemming(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/search/reviews", params={"query": "завтрак"})
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 1
        assert "завтраки" in items[0]["text"]

    async def test_search_reviews_blank_query_rejected(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/search/reviews", params={"query": "   "})
        assert response.status_code == 400
        assert response.json()["detail"] == "Поисковый запрос по отзывам не может быть пустым"
