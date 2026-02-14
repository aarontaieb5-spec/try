import pytest
from httpx import AsyncClient


async def _register_and_login(client: AsyncClient, email: str = "apt@example.com"):
    """Helper: register a user and return the access token."""
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Apartment User",
        },
    )
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "password123"},
    )
    return login_resp.json()["access_token"]


async def _create_investigation(client: AsyncClient, token: str):
    """Helper: create an investigation and return its ID."""
    resp = await client.post(
        "/api/v1/investigations/",
        json={
            "title": "Tel Aviv Search",
            "city": "Tel Aviv",
            "min_price": 4000,
            "max_price": 8000,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    return resp.json()["id"]


@pytest.mark.asyncio
async def test_create_apartment(client: AsyncClient):
    token = await _register_and_login(client)
    inv_id = await _create_investigation(client, token)

    response = await client.post(
        "/api/v1/apartments/",
        json={
            "investigation_id": inv_id,
            "source": "manual",
            "address": "Florentin 15",
            "city": "Tel Aviv",
            "neighborhood": "Florentin",
            "price": 5800,
            "rooms": 3,
            "size_sqm": 75,
            "floor": 2,
            "has_balcony": True,
            "has_elevator": True,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["address"] == "Florentin 15"
    assert data["price"] == 5800
    assert data["status"] == "new"


@pytest.mark.asyncio
async def test_list_apartments_with_filter(client: AsyncClient):
    token = await _register_and_login(client, "filter@example.com")
    inv_id = await _create_investigation(client, token)
    headers = {"Authorization": f"Bearer {token}"}

    # Create two apartments with different prices
    await client.post(
        "/api/v1/apartments/",
        json={
            "investigation_id": inv_id,
            "source": "manual",
            "city": "Tel Aviv",
            "price": 5000,
            "rooms": 2,
        },
        headers=headers,
    )
    await client.post(
        "/api/v1/apartments/",
        json={
            "investigation_id": inv_id,
            "source": "manual",
            "city": "Tel Aviv",
            "price": 8000,
            "rooms": 4,
        },
        headers=headers,
    )

    # List all
    resp = await client.get("/api/v1/apartments/", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 2

    # Filter by max price
    resp = await client.get(
        "/api/v1/apartments/", params={"max_price": 6000}, headers=headers
    )
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["price"] == 5000


@pytest.mark.asyncio
async def test_update_apartment_status(client: AsyncClient):
    token = await _register_and_login(client, "update@example.com")
    inv_id = await _create_investigation(client, token)
    headers = {"Authorization": f"Bearer {token}"}

    create_resp = await client.post(
        "/api/v1/apartments/",
        json={
            "investigation_id": inv_id,
            "source": "manual",
            "price": 6000,
            "rooms": 3,
        },
        headers=headers,
    )
    apt_id = create_resp.json()["id"]

    resp = await client.put(
        f"/api/v1/apartments/{apt_id}",
        json={"status": "interested"},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "interested"


@pytest.mark.asyncio
async def test_delete_apartment(client: AsyncClient):
    token = await _register_and_login(client, "delete@example.com")
    inv_id = await _create_investigation(client, token)
    headers = {"Authorization": f"Bearer {token}"}

    create_resp = await client.post(
        "/api/v1/apartments/",
        json={
            "investigation_id": inv_id,
            "source": "manual",
            "price": 5500,
            "rooms": 2,
        },
        headers=headers,
    )
    apt_id = create_resp.json()["id"]

    resp = await client.delete(f"/api/v1/apartments/{apt_id}", headers=headers)
    assert resp.status_code == 204

    resp = await client.get(f"/api/v1/apartments/{apt_id}", headers=headers)
    assert resp.status_code == 404
