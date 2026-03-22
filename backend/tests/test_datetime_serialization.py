from fastapi.testclient import TestClient

from tests.conftest import auth_headers


def test_datetime_fields_are_serialized_as_utc_iso_strings(client: TestClient) -> None:
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "time_user",
            "password": "secret123",
            "email": "time@example.com",
        },
    )
    assert register_response.status_code == 201
    access_token = register_response.json()["access_token"]
    headers = auth_headers(access_token)

    category_response = client.post(
        "/api/v1/categories",
        json={"name": "运动", "color": "#00aaee", "sort_order": 1},
        headers=headers,
    )
    assert category_response.status_code == 201
    category_payload = category_response.json()
    assert category_payload["created_at"].endswith("Z")

    tag_response = client.post(
        "/api/v1/tags",
        json={"name": "夜间", "color": "#22cc88"},
        headers=headers,
    )
    assert tag_response.status_code == 201
    tag_payload = tag_response.json()
    assert tag_payload["created_at"].endswith("Z")

    item_response = client.post(
        "/api/v1/items",
        json={
            "name": "晚间拉伸",
            "category_id": category_payload["id"],
            "tag_ids": [tag_response.json()["id"]],
            "color": "#ffaa00",
            "is_private": False,
        },
        headers=headers,
    )
    assert item_response.status_code == 201
    item_payload = item_response.json()
    assert item_payload["created_at"].endswith("Z")

    checkin_response = client.post(
        "/api/v1/checkins",
        json={
            "item_id": item_payload["id"],
            "checkin_at": "2026-03-22T00:30:00+08:00",
            "count_value": 2,
            "duration_minutes": 20,
            "note": "timezone check",
        },
        headers=headers,
    )
    assert checkin_response.status_code == 201
    checkin_payload = checkin_response.json()
    assert checkin_payload["checkin_at"] == "2026-03-21T16:30:00Z"
    assert checkin_payload["checkin_date"] == "2026-03-22"

    history_response = client.get(
        f"/api/v1/checkins?item_id={item_payload['id']}",
        headers=headers,
    )
    assert history_response.status_code == 200
    history_payload = history_response.json()
    assert history_payload["items"][0]["checkin_at"] == "2026-03-21T16:30:00Z"

    day_response = client.get("/api/v1/calendar/day?date=2026-03-22", headers=headers)
    assert day_response.status_code == 200
    day_payload = day_response.json()
    assert day_payload["completed_items"][0]["latest_checkin_at"] == "2026-03-21T16:30:00Z"

    item_range_response = client.get(
        f"/api/v1/calendar/item-range?item_id={item_payload['id']}&start_date=2026-03-01&end_date=2026-03-31",
        headers=headers,
    )
    assert item_range_response.status_code == 200
    item_range_payload = item_range_response.json()
    assert item_range_payload["rows"][0]["latest_checkin_at"] == "2026-03-21T16:30:00Z"
