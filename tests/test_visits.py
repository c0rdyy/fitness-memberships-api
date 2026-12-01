from fastapi.testclient import TestClient


def buy_plan(client: TestClient, plan_id: int) -> str:
    registration = client.post(
        "/clients", json={"name": "Андрей", "phone": "+79991234567"}
    )
    assert registration.status_code == 201
    url = f"/clients/{registration.json()['id']}"

    purchase = client.post(f"{url}/memberships", json={"plan_id": plan_id})
    assert purchase.status_code == 201
    return f"{url}/visits"


def test_single_visit_uses_last_session(client: TestClient):
    url = buy_plan(client, 1)

    first = client.post(url)
    assert first.status_code == 201
    assert first.json()["remaining_visits"] == 0

    second = client.post(url)
    assert second.status_code == 400
    assert second.json()["detail"] == "Нет активного абонемента"


def test_unlimited_plan_records_both_visits(client: TestClient):
    url = buy_plan(client, 3)

    first = client.post(url)
    second = client.post(url)

    assert first.status_code == second.status_code == 201
    assert first.json()["remaining_visits"] is None
    assert second.json()["remaining_visits"] is None
    assert first.json()["id"] != second.json()["id"]


def test_visit_history_returns_newest_first(client: TestClient):
    url = buy_plan(client, 3)

    empty = client.get(url)
    assert empty.status_code == 200
    assert empty.json() == []

    first = client.post(url)
    second = client.post(url)
    assert first.status_code == second.status_code == 201

    history = client.get(url)
    assert history.status_code == 200
    assert [visit["id"] for visit in history.json()] == [
        second.json()["id"],
        first.json()["id"],
    ]
