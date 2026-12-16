from datetime import date, timedelta

from httpx import AsyncClient
from sqlalchemy import text


class TestStayTriggers:
    """Проверка того, что бизнес-правила выполняют триггеры PostgreSQL, а API возвращает их русский текст."""

    async def test_capacity_exceeded_rejected_by_trigger(self, user_client: AsyncClient):
        today = date.today()
        response = await user_client.post(
            "/api/v1/stays/create",
            json={
                "client_id": 4,
                "room_id": 4,
                "actual_check_in": today.isoformat(),
                "guests_count": 2,
            },
        )
        assert response.status_code == 400
        assert response.json()["detail"] == "Количество гостей превышает вместимость номера!"

    async def test_checkout_not_after_checkin_rejected_by_trigger(self, user_client: AsyncClient):
        check_in = date.today() - timedelta(days=1)
        response = await user_client.patch(
            "/api/v1/stays/5",
            json={"actual_check_out": check_in.isoformat()},
        )
        assert response.status_code == 400
        detail = response.json()["detail"]
        assert detail.startswith("Дата выезда")
        assert "не может быть раньше или равна дате заезда" in detail

    async def test_service_date_outside_stay_rejected_by_trigger(self, user_client: AsyncClient):
        outside_date = date.today() - timedelta(days=10)
        response = await user_client.patch(
            "/api/v1/provided-services/1",
            json={"date": outside_date.isoformat()},
        )
        assert response.status_code == 400
        detail = response.json()["detail"]
        assert detail.startswith("Ошибка: дата оказания услуги")
        assert "выходит за рамки проживания" in detail

    async def test_delete_room_with_stay_history_rejected_by_trigger(self, admin_client: AsyncClient):
        response = await admin_client.delete("/api/v1/rooms/1")
        assert response.status_code == 400
        assert response.json()["detail"] == (
            "Ошибка: нельзя удалить номер (101), так как с ним связана история проживаний"
        )

    async def test_delete_active_client_rejected_by_trigger(self, admin_client: AsyncClient):
        create_resp = await admin_client.post(
            "/api/v1/clients/create",
            json={"full_name": "Проживающий Без Брони", "passport": "4599 000777"},
        )
        assert create_resp.status_code == 201, create_resp.text
        client_id = create_resp.json()["id"]

        stay_resp = await admin_client.post(
            "/api/v1/stays/create",
            json={
                "client_id": client_id,
                "room_id": 4,
                "actual_check_in": date.today().isoformat(),
                "guests_count": 1,
            },
        )
        assert stay_resp.status_code == 201, stay_resp.text

        response = await admin_client.delete(f"/api/v1/clients/{client_id}")
        assert response.status_code == 400
        assert response.json()["detail"] == "Нельзя удалить клиента, так как он в настоящее время находится в отеле."

    async def test_delete_client_with_booking_history_rejected_by_fk(self, admin_client: AsyncClient):
        response = await admin_client.delete("/api/v1/clients/1")
        assert response.status_code == 409
        assert response.json()["detail"] == "Нельзя удалить клиента: у него есть записи о бронированиях или проживаниях"

    async def test_delete_stay_cascades_services_and_writes_log(
        self, admin_client: AsyncClient, db_transaction
    ):
        today = date.today()
        create_resp = await admin_client.post(
            "/api/v1/stays/create",
            json={
                "client_id": 4,
                "room_id": 4,
                "actual_check_in": today.isoformat(),
                "days_count": 1,
                "guests_count": 1,
            },
        )
        assert create_resp.status_code == 201, create_resp.text
        stay_id = create_resp.json()["id"]

        service_resp = await admin_client.post(
            "/api/v1/provided-services/create",
            json={"stay_id": stay_id, "service_id": 1, "quantity": 2, "date": today.isoformat()},
        )
        assert service_resp.status_code == 201, service_resp.text

        delete_resp = await admin_client.delete(f"/api/v1/stays/{stay_id}")
        assert delete_resp.status_code == 204

        services_resp = await admin_client.get(f"/api/v1/provided-services/?stay_id={stay_id}")
        assert services_resp.status_code == 200
        assert services_resp.json() == []

        log_rows = (
            await db_transaction.execute(
                text("SELECT table_name, record_id FROM deletion_log WHERE record_id = :stay_id"),
                {"stay_id": stay_id},
            )
        ).all()
        assert len(log_rows) == 1
        assert log_rows[0].table_name == "stays"


class TestOperationalCrud:
    """Базовые операции создания и чтения операционных сущностей."""

    async def test_client_crud(self, user_client: AsyncClient):
        create_resp = await user_client.post(
            "/api/v1/clients/create",
            json={
                "full_name": "Тестов Тест Тестович",
                "phone": "+7-900-000-00-00",
                "passport": "4599 000001",
                "email": "testov@example.com",
                "birth_date": "1999-05-20",
            },
        )
        assert create_resp.status_code == 201, create_resp.text
        client_id = create_resp.json()["id"]

        patch_resp = await user_client.patch(f"/api/v1/clients/{client_id}", json={"phone": "+7-900-111-22-33"})
        assert patch_resp.status_code == 200
        assert patch_resp.json()["phone"] == "+7-900-111-22-33"

        duplicate_resp = await user_client.post(
            "/api/v1/clients/create",
            json={"full_name": "Дубликат", "passport": "4599 000001"},
        )
        assert duplicate_resp.status_code == 409

    async def test_user_cannot_delete_room_or_edit_payment(self, user_client: AsyncClient):
        room_resp = await user_client.delete("/api/v1/rooms/8")
        assert room_resp.status_code == 403

        payment_resp = await user_client.patch("/api/v1/payments/1", json={"amount": 100})
        assert payment_resp.status_code == 403

    async def test_create_and_list_payment_for_stay(self, user_client: AsyncClient):
        today = date.today()
        create_resp = await user_client.post(
            "/api/v1/payments/create",
            json={"stay_id": 4, "payment_type_id": 2, "amount": 15000.00, "date": today.isoformat()},
        )
        assert create_resp.status_code == 201, create_resp.text

        list_resp = await user_client.get("/api/v1/payments/?stay_id=4")
        assert list_resp.status_code == 200
        amounts = [float(p["amount"]) for p in list_resp.json()]
        assert 15000.00 in amounts
