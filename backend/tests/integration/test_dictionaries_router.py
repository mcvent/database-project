from httpx import AsyncClient


class TestDictionariesPermissions:
    """Проверка разграничения прав и состава полей справочников для ролей admin и user."""

    async def test_admin_sees_full_payment_type_fields(self, admin_client: AsyncClient):
        response = await admin_client.get("/api/v1/payment-types/")
        assert response.status_code == 200
        records = response.json()
        assert len(records) >= 3
        assert {"id", "name", "commision"} <= set(records[0].keys())

    async def test_user_gets_short_payment_type_without_commision(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/payment-types/")
        assert response.status_code == 200
        records = response.json()
        assert len(records) >= 3
        for record in records:
            assert set(record.keys()) == {"id", "name"}

    async def test_user_gets_short_hotel_and_service_responses(self, user_client: AsyncClient):
        hotels_resp = await user_client.get("/api/v1/hotels/")
        assert hotels_resp.status_code == 200
        for hotel in hotels_resp.json():
            assert set(hotel.keys()) == {"id", "name", "address", "stars"}

        hotel_resp = await user_client.get("/api/v1/hotels/1")
        assert hotel_resp.status_code == 200
        assert "rating" not in hotel_resp.json()

        services_resp = await user_client.get("/api/v1/services/")
        assert services_resp.status_code == 200
        for service in services_resp.json():
            assert set(service.keys()) == {"id", "name", "unit"}

        room_types_resp = await user_client.get("/api/v1/room-types/")
        assert room_types_resp.status_code == 200
        for room_type in room_types_resp.json():
            assert set(room_type.keys()) == {"id", "hotel_id", "name", "description"}

        statuses_resp = await user_client.get("/api/v1/booking-statuses/")
        assert statuses_resp.status_code == 200
        assert all(set(s.keys()) == {"id", "name"} for s in statuses_resp.json())

        positions_resp = await user_client.get("/api/v1/positions/")
        assert positions_resp.status_code == 200
        assert all(set(p.keys()) == {"id", "name"} for p in positions_resp.json())

    async def test_user_cannot_modify_any_dictionary(self, user_client: AsyncClient):
        endpoints = [
            "/api/v1/hotels/create",
            "/api/v1/booking-statuses/create",
            "/api/v1/payment-types/create",
            "/api/v1/positions/create",
            "/api/v1/room-types/create",
            "/api/v1/room-types/rates/create",
            "/api/v1/services/create",
            "/api/v1/services/rates/create",
        ]
        for url in endpoints:
            response = await user_client.post(url, json={})
            assert response.status_code == 403, url
            assert response.json()["detail"] == "Недостаточно прав для выполнения операции"

        delete_resp = await user_client.delete("/api/v1/hotels/999")
        assert delete_resp.status_code == 403
        patch_resp = await user_client.patch("/api/v1/payment-types/1", json={"commision": 5})
        assert patch_resp.status_code == 403

    async def test_admin_crud_hotel_lifecycle(self, admin_client: AsyncClient):
        create_resp = await admin_client.post(
            "/api/v1/hotels/create",
            json={"name": "Тестовая гостиница", "address": "г. Казань, ул. Баумана, д. 5", "rating": 4.5, "stars": 4},
        )
        assert create_resp.status_code == 201, create_resp.text
        hotel = create_resp.json()
        hotel_id = hotel["id"]
        assert hotel["name"] == "Тестовая гостиница"

        update_resp = await admin_client.patch(f"/api/v1/hotels/{hotel_id}", json={"stars": 5})
        assert update_resp.status_code == 200
        assert update_resp.json()["stars"] == 5
        assert update_resp.json()["address"] == "г. Казань, ул. Баумана, д. 5"

        delete_resp = await admin_client.delete(f"/api/v1/hotels/{hotel_id}")
        assert delete_resp.status_code == 204

        missing_resp = await admin_client.get(f"/api/v1/hotels/{hotel_id}")
        assert missing_resp.status_code == 404
        assert missing_resp.json()["detail"] == f"Отель с идентификатором {hotel_id} не найден"

    async def test_pagination_works(self, admin_client: AsyncClient):
        response = await admin_client.get("/api/v1/hotels/?skip=1&limit=1")
        assert response.status_code == 200
        records = response.json()
        assert len(records) == 1
        assert records[0]["id"] == 2


class TestRatesAndPricelist:
    """Проверка валидации периодов тарифов и чтения прейскуранта услуг."""

    async def test_create_room_rate_with_invalid_period_rejected(self, admin_client: AsyncClient):
        response = await admin_client.post(
            "/api/v1/room-types/rates/create",
            json={
                "room_type_id": 1,
                "start_date": "2027-05-10",
                "end_date": "2027-05-01",
                "price_per_night": 10000,
            },
        )
        assert response.status_code == 422
        assert "Дата начала действия тарифа должна быть раньше даты окончания" in response.json()["detail"]

    async def test_update_room_rate_with_invalid_period_rejected(self, admin_client: AsyncClient):
        response = await admin_client.patch(
            "/api/v1/room-types/rates/3",
            json={"start_date": "2027-12-31"},
        )
        assert response.status_code == 400
        assert response.json()["detail"] == "Дата начала действия тарифа должна быть раньше даты окончания"

    async def test_service_rate_crud(self, admin_client: AsyncClient):
        create_resp = await admin_client.post(
            "/api/v1/services/rates/create",
            json={
                "service_id": 1,
                "start_date": "2027-01-01",
                "end_date": "2027-12-31",
                "price": 650.50,
            },
        )
        assert create_resp.status_code == 201, create_resp.text
        rate_id = create_resp.json()["id"]

        update_resp = await admin_client.patch(f"/api/v1/services/rates/{rate_id}", json={"price": 700.00})
        assert update_resp.status_code == 200
        assert float(update_resp.json()["price"]) == 700.00

        delete_resp = await admin_client.delete(f"/api/v1/services/rates/{rate_id}")
        assert delete_resp.status_code == 204

    async def test_admin_service_rates_list_has_ids(self, admin_client: AsyncClient):
        admin_resp = await admin_client.get("/api/v1/services/rates")
        assert admin_resp.status_code == 200
        admin_items = admin_resp.json()
        assert len(admin_items) >= 5
        assert {"id", "service_id", "start_date", "end_date", "price"} <= set(admin_items[0].keys())

    async def test_user_service_rates_list_without_ids(self, user_client: AsyncClient):
        user_resp = await user_client.get("/api/v1/services/rates")
        assert user_resp.status_code == 200
        user_items = user_resp.json()
        assert len(user_items) >= 5
        for item in user_items:
            assert set(item.keys()) == {"service_name", "start_date", "end_date", "price"}

    async def test_actual_services_pricelist_from_view(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/services/pricelist")
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 5
        names = {item["service_name"] for item in items}
        assert "Завтрак" in names
        breakfast = next(item for item in items if item["service_name"] == "Завтрак")
        assert float(breakfast["current_price"]) == 500.00
        assert breakfast["unit_of_measure"] == "шт"


class TestMasterDetailForms:
    """Проверка мастер-детальных форм «один ко многим»."""

    async def test_room_type_details_returns_rooms_and_rates(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/room-types/1/details")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Люкс"
        assert data["hotel_id"] == 1
        assert [room["room_number"] for room in data["rooms"]] == ["101"]
        assert len(data["room_rates"]) == 2
        prices = sorted(float(rate["price_per_night"]) for rate in data["room_rates"])
        assert prices == [12000.00, 15000.00]

    async def test_room_type_details_not_found(self, admin_client: AsyncClient):
        response = await admin_client.get("/api/v1/room-types/9999/details")
        assert response.status_code == 404
        assert response.json()["detail"] == "Тип номера с идентификатором 9999 не найден"

    async def test_stay_details_returns_services_and_payments(self, user_client: AsyncClient):
        response = await user_client.get("/api/v1/stays/1/details")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == 1
        assert len(data["provided_services"]) == 2
        assert len(data["payments"]) == 1
        assert float(data["payments"][0]["amount"]) == 58250.00
        quantities = sorted(s["quantity"] for s in data["provided_services"])
        assert quantities == [5, 15]
