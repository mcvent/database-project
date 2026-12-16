from datetime import date, timedelta

from httpx import AsyncClient
from sqlalchemy import text


class TestBookingsCrudAndViews:
    """Проверка просмотра броней и ввода/изменения/отмены через обновляемые представления."""

    async def test_list_and_get_booking(self, user_client: AsyncClient):
        list_resp = await user_client.get("/api/v1/bookings/?status_id=1")
        assert list_resp.status_code == 200
        bookings = list_resp.json()
        assert len(bookings) >= 3
        assert all(b["status_id"] == 1 for b in bookings)

        booking_id = bookings[0]["id"]
        get_resp = await user_client.get(f"/api/v1/bookings/{booking_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["id"] == booking_id

        missing_resp = await user_client.get("/api/v1/bookings/99999")
        assert missing_resp.status_code == 404
        assert missing_resp.json()["detail"] == "Бронирование с идентификатором 99999 не найдено"

    async def test_create_via_new_booking_view_creates_prepayment(
        self, user_client: AsyncClient, db_transaction
    ):
        today = date.today()
        response = await user_client.post(
            "/api/v1/bookings/create-via-view",
            json={
                "client_passport": "4511 345678",
                "room_type_id": 1,
                "check_in_date": (today + timedelta(days=30)).isoformat(),
                "check_out_date": (today + timedelta(days=33)).isoformat(),
                "guests_count": 2,
                "prepayment": 3000.00,
            },
        )
        assert response.status_code == 201, response.text
        booking = response.json()
        assert booking["client_id"] == 3
        assert booking["guests_count"] == 2
        assert booking["booking_date"] == today.isoformat()

        payments = (
            await db_transaction.execute(
                text("SELECT amount FROM payments WHERE booking_id = :bid"),
                {"bid": booking["id"]},
            )
        ).scalars().all()
        assert [float(p) for p in payments] == [3000.00]

    async def test_create_via_new_booking_view_unknown_passport_rejected(self, user_client: AsyncClient):
        today = date.today()
        response = await user_client.post(
            "/api/v1/bookings/create-via-view",
            json={
                "client_passport": "0000 000000",
                "room_type_id": 1,
                "check_in_date": (today + timedelta(days=5)).isoformat(),
                "check_out_date": (today + timedelta(days=7)).isoformat(),
                "guests_count": 1,
                "prepayment": 0,
            },
        )
        assert response.status_code == 400
        assert response.json()["detail"] == "Клиент с паспортом 0000 000000 не найден"

    async def test_create_via_new_booking_view_invalid_dates_rejected(self, user_client: AsyncClient):
        today = date.today()
        response = await user_client.post(
            "/api/v1/bookings/create-via-view",
            json={
                "client_passport": "4511 345678",
                "room_type_id": 1,
                "check_in_date": today.isoformat(),
                "check_out_date": today.isoformat(),
                "guests_count": 1,
                "prepayment": 0,
            },
        )
        assert response.status_code == 400
        assert response.json()["detail"] == "Дата заезда должна быть раньше даты выезда"

    async def test_update_via_active_view_and_client_change_protection(self, user_client: AsyncClient):
        update_resp = await user_client.patch(
            "/api/v1/bookings/6/via-view",
            json={"guests_count": 3},
        )
        assert update_resp.status_code == 200
        assert update_resp.json()["guests_count"] == 3

        change_client_resp = await user_client.patch(
            "/api/v1/bookings/6/via-view",
            json={"client_id": 2},
        )
        assert change_client_resp.status_code == 400
        assert change_client_resp.json()["detail"] == "Запрещено менять клиента в уже созданной брони"

        cancel_resp = await user_client.patch(
            "/api/v1/bookings/6/via-view",
            json={"status_id": 3},
        )
        assert cancel_resp.status_code == 200
        assert cancel_resp.json()["status_id"] == 3

    async def test_delete_via_active_view_cancels_and_refunds_prepayment(
        self, user_client: AsyncClient, db_transaction
    ):
        delete_resp = await user_client.delete("/api/v1/bookings/6/via-view")
        assert delete_resp.status_code == 204

        row = (
            await db_transaction.execute(
                text(
                    "SELECT b.status_id, "
                    "(SELECT amount FROM payments WHERE booking_id = b.id AND amount < 0) AS refund "
                    "FROM bookings b WHERE b.id = 6"
                )
            )
        ).one()
        assert row.status_id == 3
        assert float(row.refund) == -5000.00

        repeat_resp = await user_client.delete("/api/v1/bookings/6/via-view")
        assert repeat_resp.status_code == 404

    async def test_two_guests_view_enforces_cascaded_check_option(self, user_client: AsyncClient):
        valid_resp = await user_client.post(
            "/api/v1/bookings/two-guests-via-view",
            json={
                "client_id": 3,
                "room_type_id": 6,
                "status_id": 1,
                "employee_id": 4,
                "check_in_date": "2026-12-20",
                "check_out_date": "2026-12-23",
                "guests_count": 2,
                "prepayment": 1000.00,
            },
        )
        assert valid_resp.status_code == 201, valid_resp.text
        assert valid_resp.json()["guests_count"] == 2
        assert valid_resp.json()["check_in_date"] == "2026-12-20"
        assert valid_resp.json()["check_out_date"] == "2026-12-23"

        bad_dates_resp = await user_client.post(
            "/api/v1/bookings/two-guests-via-view",
            json={
                "client_id": 3,
                "room_type_id": 6,
                "check_in_date": "2026-12-23",
                "check_out_date": "2026-12-20",
                "guests_count": 2,
            },
        )
        assert bad_dates_resp.status_code == 400
        assert "дата заезда" in bad_dates_resp.json()["detail"]

        bad_guests_resp = await user_client.post(
            "/api/v1/bookings/two-guests-via-view",
            json={
                "client_id": 3,
                "room_type_id": 6,
                "check_in_date": "2026-12-20",
                "check_out_date": "2026-12-23",
                "guests_count": 3,
            },
        )
        assert bad_guests_resp.status_code == 409
        assert "WITH CHECK OPTION" in bad_guests_resp.json()["detail"]

        bad_status_resp = await user_client.post(
            "/api/v1/bookings/two-guests-via-view",
            json={
                "client_id": 3,
                "room_type_id": 6,
                "status_id": 2,
                "check_in_date": "2026-12-20",
                "check_out_date": "2026-12-23",
                "guests_count": 2,
            },
        )
        assert bad_status_resp.status_code == 409
        assert "WITH CHECK OPTION" in bad_status_resp.json()["detail"]
