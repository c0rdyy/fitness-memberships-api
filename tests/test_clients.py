from fastapi.testclient import TestClient


def test_register_client_returns_created_client(client: TestClient):
    payload = {"name": "Андрей", "phone": "+79991234567"}

    response = client.post("/clients", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["name"] == payload["name"]
    assert body["phone"] == payload["phone"]


def test_register_client_with_duplicate_phone_returns_409(client: TestClient):
    phone = "+79991234567"
    first = client.post("/clients", json={"name": "Андрей", "phone": phone})
    assert first.status_code == 201

    duplicate = client.post("/clients", json={"name": "Иван", "phone": phone})

    assert duplicate.status_code == 409
