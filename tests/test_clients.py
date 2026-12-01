from fastapi.testclient import TestClient


def test_register_client_returns_created_client(client: TestClient):
    payload = {"name": "Андрей", "phone": "+77011234567"}

    response = client.post("/clients", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["name"] == payload["name"]
    assert body["phone"] == payload["phone"]


def test_register_client_with_short_phone_returns_422(client: TestClient):
    response = client.post("/clients", json={"name": "Андрей", "phone": "+7701123456"})

    assert response.status_code == 422


def test_register_client_with_duplicate_phone_returns_409(client: TestClient):
    phone = "+79991234567"
    first = client.post("/clients", json={"name": "Андрей", "phone": phone})
    assert first.status_code == 201

    duplicate = client.post("/clients", json={"name": "Иван", "phone": phone})

    assert duplicate.status_code == 409


def test_client_card_shows_membership_after_purchase(client: TestClient):
    registration = client.post(
        "/clients", json={"name": "Андрей", "phone": "+79991234567"}
    )
    assert registration.status_code == 201
    url = f"/clients/{registration.json()['id']}"

    before = client.get(url)
    assert before.status_code == 200
    assert before.json() == {**registration.json(), "active_membership": None}

    purchase = client.post(f"{url}/memberships", json={"plan_id": 1})
    assert purchase.status_code == 201

    after = client.get(url)
    assert after.status_code == 200
    assert after.json()["active_membership"] == purchase.json()


def test_unknown_client_returns_404(client: TestClient):
    assert client.get("/clients/999").status_code == 404
