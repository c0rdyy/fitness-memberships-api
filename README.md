## Установка

Перед запуском необходимо выполнить следующие команды:
```sh
git clone https://github.com/c0rdyy/fitness-memberships-api.git
cd fitness-memberships-api
uv sync --locked
```

## Запуск

Команда запускает локальный сервер на "http://127.0.0.1:8000"
```sh
uv run uvicorn app.main:app --reload
```

## Тесты

Выполняйте команды из корня проекта.

```sh
# Весь набор тестов
uv run python -m pytest -q

# Все тесты посещений из одного файла
uv run python -m pytest -q tests/test_visits.py

# Только проверка порядка записей в истории посещений
uv run python -m pytest -q tests/test_visits.py::test_visit_history_returns_newest_first
```

## Пример работы

Запустите сервер и выполните запросы по порядку в другом терминале.

### 1. Зарегистрировать клиента

Передайте телефон в поле `phone` в формате `+7` и десять цифр подряд, например `+79991234567`.

```sh
curl -i -X POST http://127.0.0.1:8000/clients \
  -H 'Content-Type: application/json' \
  -d '{"name":"Анна","phone":"+79991234567"}'
```

Пример ответа (`201 Created`):

```json
{"id":1,"name":"Анна","phone":"+79991234567"}
```

### 2. Продать клиенту разовый абонемент

Подставьте в `client_id` значение `id` из первого ответа. Тариф `plan_id=1` включает одно посещение.

```sh
client_id=1
curl -i -X POST "http://127.0.0.1:8000/clients/$client_id/memberships" \
  -H 'Content-Type: application/json' \
  -d '{"plan_id":1}'
```

Пример ответа (`201 Created`) для покупки 1 декабря 2026 года:

```json
{
  "id": 1,
  "client_id": 1,
  "plan_id": 1,
  "purchased_on": "2026-12-01",
  "expires_on": "2026-12-08",
  "remaining_visits": 1
}
```
