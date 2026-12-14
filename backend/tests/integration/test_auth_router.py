from httpx import AsyncClient

from tests.constants import TEST_PASSWORD


class TestAuthFlow:
    """Интеграционные тесты входа, ротации токенов и разграничения прав."""

    async def test_health_endpoint(self, async_client: AsyncClient):
        response = await async_client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "исправен"

    async def test_protected_endpoint_without_token(self, async_client: AsyncClient):
        response = await async_client.get("/api/v1/users/me")
        assert response.status_code in (401, 403)

    async def test_login_wrong_password(self, async_client: AsyncClient, seeded_user):
        response = await async_client.post(
            "/api/v1/auth/login",
            json={"email_or_username": seeded_user.email, "password": "wrong"},
        )
        assert response.status_code == 401
        assert response.json()["detail"] == "Неверная почта, имя пользователя или пароль"

    async def test_full_auth_cycle(self, async_client: AsyncClient, seeded_user, _clear_redis):
        login_resp = await async_client.post(
            "/api/v1/auth/login",
            json={"email_or_username": seeded_user.username, "password": TEST_PASSWORD},
        )
        assert login_resp.status_code == 200, login_resp.text
        tokens = login_resp.json()

        me_resp = await async_client.get(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
        )
        assert me_resp.status_code == 200
        assert me_resp.json()["role"] == "user"

        refresh_resp = await async_client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": tokens["refresh_token"]},
        )
        assert refresh_resp.status_code == 200
        new_tokens = refresh_resp.json()
        assert new_tokens["refresh_token"] != tokens["refresh_token"]

        replay_resp = await async_client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": tokens["refresh_token"]},
        )
        assert replay_resp.status_code == 401

        logout_resp = await async_client.post(
            "/api/v1/auth/logout",
            json={"refresh_token": new_tokens["refresh_token"]},
        )
        assert logout_resp.status_code == 204

        after_logout = await async_client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": new_tokens["refresh_token"]},
        )
        assert after_logout.status_code == 401

    async def test_regular_user_cannot_list_users(self, async_client: AsyncClient, seeded_user):
        tokens = (
            await async_client.post(
                "/api/v1/auth/login",
                json={"email_or_username": seeded_user.email, "password": TEST_PASSWORD},
            )
        ).json()
        response = await async_client.get(
            "/api/v1/users/",
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
        )
        assert response.status_code == 403
        assert response.json()["detail"] == "Недостаточно прав для выполнения операции"

    async def test_admin_can_list_and_create_users(self, admin_client: AsyncClient):
        response = await admin_client.get("/api/v1/users/")
        assert response.status_code == 200

        create_resp = await admin_client.post(
            "/api/v1/users/",
            json={
                "email": "new@hotel.ru",
                "username": "new_user",
                "password": TEST_PASSWORD,
                "role": "user",
            },
        )
        assert create_resp.status_code == 201, create_resp.text
        assert create_resp.json()["role"] == "user"
