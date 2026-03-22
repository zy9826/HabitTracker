from fastapi.testclient import TestClient

from tests.conftest import auth_headers


def test_privacy_flow(client: TestClient) -> None:
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "privacy_user",
            "password": "secret123",
            "email": "privacy@example.com",
        },
    )
    assert register_response.status_code == 201
    access_token = register_response.json()["access_token"]
    headers = auth_headers(access_token)

    no_password_private_create = client.post(
        "/api/v1/items",
        json={
            "name": "Private draft",
            "tag_ids": [],
            "color": "#111111",
            "is_private": True,
        },
        headers=headers,
    )
    assert no_password_private_create.status_code == 400

    set_password = client.put(
        "/api/v1/users/me/privacy-password",
        json={"new_privacy_password": "privacy123"},
        headers=headers,
    )
    assert set_password.status_code == 204

    privacy_status_locked = client.get("/api/v1/privacy/status", headers=headers)
    assert privacy_status_locked.status_code == 200
    assert privacy_status_locked.json() == {
        "privacy_unlocked": False,
        "has_privacy_password": True,
    }

    public_item_response = client.post(
        "/api/v1/items",
        json={
            "name": "Public item",
            "tag_ids": [],
            "color": "#00aaee",
            "is_private": False,
        },
        headers=headers,
    )
    assert public_item_response.status_code == 201
    public_item = public_item_response.json()

    locked_private_create = client.post(
        "/api/v1/items",
        json={
            "name": "Private item",
            "tag_ids": [],
            "color": "#ff3366",
            "is_private": True,
        },
        headers=headers,
    )
    assert locked_private_create.status_code == 403

    unlock_response = client.post(
        "/api/v1/privacy/unlock",
        json={"privacy_password": "privacy123"},
        headers=headers,
    )
    assert unlock_response.status_code == 200
    privacy_token = unlock_response.json()["privacy_token"]
    unlocked_headers = auth_headers(access_token, privacy_token)

    privacy_status_unlocked = client.get("/api/v1/privacy/status", headers=unlocked_headers)
    assert privacy_status_unlocked.status_code == 200
    assert privacy_status_unlocked.json() == {
        "privacy_unlocked": True,
        "has_privacy_password": True,
    }

    invalid_auth_with_privacy_token = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {privacy_token}"},
    )
    assert invalid_auth_with_privacy_token.status_code == 401

    private_item_response = client.post(
        "/api/v1/items",
        json={
            "name": "Private item",
            "tag_ids": [],
            "color": "#ff3366",
            "is_private": True,
        },
        headers=unlocked_headers,
    )
    assert private_item_response.status_code == 201
    private_item = private_item_response.json()

    private_checkin_response = client.post(
        "/api/v1/checkins",
        json={
            "item_id": private_item["id"],
            "checkin_at": "2026-03-21T00:30:00+08:00",
            "count_value": 2,
            "duration_minutes": 15,
            "note": "private checkin",
        },
        headers=unlocked_headers,
    )
    assert private_checkin_response.status_code == 201
    private_checkin = private_checkin_response.json()
    assert private_checkin["checkin_at"] == "2026-03-20T16:30:00Z"
    assert private_checkin["checkin_date"] == "2026-03-21"

    public_checkin_response = client.post(
        "/api/v1/checkins",
        json={
            "item_id": public_item["id"],
            "checkin_at": "2026-03-21T07:00:00Z",
            "count_value": 1,
        },
        headers=headers,
    )
    assert public_checkin_response.status_code == 201

    unlocked_items = client.get("/api/v1/items", headers=unlocked_headers)
    assert unlocked_items.status_code == 200
    assert unlocked_items.json()["total"] == 2

    locked_items = client.get("/api/v1/items", headers=headers)
    assert locked_items.status_code == 200
    assert locked_items.json()["total"] == 1
    assert locked_items.json()["items"][0]["name"] == "Public item"

    locked_private_history = client.get(
        f"/api/v1/checkins?item_id={private_item['id']}",
        headers=headers,
    )
    assert locked_private_history.status_code == 404

    locked_private_update = client.put(
        f"/api/v1/items/{private_item['id']}",
        json={
            "name": "Private item updated",
            "tag_ids": [],
            "color": "#ff3366",
            "is_private": True,
        },
        headers=headers,
    )
    assert locked_private_update.status_code == 404

    day_locked = client.get("/api/v1/calendar/day?date=2026-03-21", headers=headers)
    assert day_locked.status_code == 200
    day_locked_payload = day_locked.json()
    assert day_locked_payload["active_item_count"] == 1
    assert day_locked_payload["completed_item_count"] == 1
    assert day_locked_payload["total_checkins"] == 1
    assert [item["item_name"] for item in day_locked_payload["completed_items"]] == ["Public item"]

    day_unlocked = client.get("/api/v1/calendar/day?date=2026-03-21", headers=unlocked_headers)
    assert day_unlocked.status_code == 200
    day_unlocked_payload = day_unlocked.json()
    assert day_unlocked_payload["active_item_count"] == 2
    assert day_unlocked_payload["completed_item_count"] == 2
    assert day_unlocked_payload["total_checkins"] == 2

    range_locked = client.get(
        "/api/v1/calendar/range?start_date=2026-03-01&end_date=2026-03-31",
        headers=headers,
    )
    assert range_locked.status_code == 200
    assert len(range_locked.json()["events"]) == 1

    range_unlocked = client.get(
        "/api/v1/calendar/range?start_date=2026-03-01&end_date=2026-03-31",
        headers=unlocked_headers,
    )
    assert range_unlocked.status_code == 200
    assert len(range_unlocked.json()["events"]) == 2

    item_range_locked = client.get(
        f"/api/v1/calendar/item-range?item_id={private_item['id']}&start_date=2026-03-01&end_date=2026-03-31",
        headers=headers,
    )
    assert item_range_locked.status_code == 404

    item_range_unlocked = client.get(
        f"/api/v1/calendar/item-range?item_id={private_item['id']}&start_date=2026-03-01&end_date=2026-03-31",
        headers=unlocked_headers,
    )
    assert item_range_unlocked.status_code == 200
    item_range_payload = item_range_unlocked.json()
    assert item_range_payload["item_name"] == "Private item"
    assert item_range_payload["completed_days"] == 1
    assert item_range_payload["total_checkins"] == 1
    assert item_range_payload["total_duration_minutes"] == 15
    assert item_range_payload["rows"][0]["checkin_date"] == "2026-03-21"
    assert item_range_payload["rows"][0]["checkin_count"] == 1
    assert item_range_payload["rows"][0]["total_count_value"] == 2
    assert item_range_payload["rows"][0]["notes"] == ["private checkin"]

    locked_delete = client.delete(f"/api/v1/checkins/{private_checkin['id']}", headers=headers)
    assert locked_delete.status_code == 404

    unlocked_delete = client.delete(f"/api/v1/checkins/{private_checkin['id']}", headers=unlocked_headers)
    assert unlocked_delete.status_code == 204
