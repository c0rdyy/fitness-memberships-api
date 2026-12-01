from fastapi.testclient import TestClient


def test_cannot_buy_second_active_membership(client: TestClient):
    registration = client.post(
        "/clients", json={"name": "Андрей", "phone": "+79991234567"}
    )
    assert registration.status_code == 201
    client_id = registration.json()["id"]
    url = f"/clients/{client_id}/memberships"

    first = client.post(url, json={"plan_id": 1})
    assert first.status_code == 201

    second = client.post(url, json={"plan_id": 2})
    assert second.status_code == 409
