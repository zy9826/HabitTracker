from fastapi.testclient import TestClient

from tests.conftest import auth_headers


def test_personal_access_tokens_support_external_api_access(client: TestClient) -> None:
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "token_user",
            "password": "secret123",
            "email": "token@example.com",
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
    category_id = category_response.json()["id"]

    set_password = client.put(
        "/api/v1/users/me/privacy-password",
        json={"new_privacy_password": "privacy123"},
        headers=headers,
    )
    assert set_password.status_code == 204

    unlock_response = client.post(
        "/api/v1/privacy/unlock",
        json={"privacy_password": "privacy123"},
        headers=headers,
    )
    assert unlock_response.status_code == 200
    privacy_token = unlock_response.json()["privacy_token"]
    unlocked_headers = auth_headers(access_token, privacy_token)

    public_item_response = client.post(
        "/api/v1/items",
        json={
            "name": "公开习惯",
            "category_id": category_id,
            "tag_ids": [],
            "color": "#33aaee",
            "is_private": False,
        },
        headers=headers,
    )
    assert public_item_response.status_code == 201
    public_item = public_item_response.json()

    private_item_response = client.post(
        "/api/v1/items",
        json={
            "name": "私密习惯",
            "category_id": category_id,
            "tag_ids": [],
            "color": "#ff3366",
            "is_private": True,
        },
        headers=unlocked_headers,
    )
    assert private_item_response.status_code == 201
    private_item = private_item_response.json()

    public_token_response = client.post(
        "/api/v1/users/me/access-tokens",
        json={
            "name": "public-script",
            "can_access_private_items": False,
            "note": "public only",
        },
        headers=headers,
    )
    assert public_token_response.status_code == 201
    public_pat = public_token_response.json()["token"]
    public_pat_headers = {"Authorization": f"Bearer {public_pat}"}

    blocked_token_creation_response = client.post(
        "/api/v1/users/me/access-tokens",
        json={
            "name": "blocked-script",
            "can_access_private_items": True,
        },
        headers=public_pat_headers,
    )
    assert blocked_token_creation_response.status_code == 403

    private_token_response = client.post(
        "/api/v1/users/me/access-tokens",
        json={
            "name": "private-script",
            "can_access_private_items": True,
            "note": "full access",
        },
        headers=unlocked_headers,
    )
    assert private_token_response.status_code == 201
    private_pat = private_token_response.json()["token"]
    private_pat_headers = {"Authorization": f"Bearer {private_pat}"}

    blocked_privacy_unlock_response = client.post(
        "/api/v1/privacy/unlock",
        json={"privacy_password": "privacy123"},
        headers=public_pat_headers,
    )
    assert blocked_privacy_unlock_response.status_code == 403

    me_response = client.get("/api/v1/users/me", headers=public_pat_headers)
    assert me_response.status_code == 200
    assert me_response.json()["username"] == "token_user"

    categories_response = client.get("/api/v1/categories", headers=public_pat_headers)
    assert categories_response.status_code == 200
    assert categories_response.json()["total"] == 1

    public_items_response = client.get("/api/v1/items", headers=public_pat_headers)
    assert public_items_response.status_code == 200
    assert [item["name"] for item in public_items_response.json()["items"]] == ["公开习惯"]

    private_items_response = client.get("/api/v1/items", headers=private_pat_headers)
    assert private_items_response.status_code == 200
    assert private_items_response.json()["total"] == 2

    blocked_private_checkin = client.post(
        "/api/v1/checkins",
        json={
            "item_id": private_item["id"],
            "checkin_at": "2026-03-22T20:15:00+08:00",
            "count_value": 1,
        },
        headers=public_pat_headers,
    )
    assert blocked_private_checkin.status_code == 404

    private_checkin_response = client.post(
        "/api/v1/checkins",
        json={
            "item_id": private_item["id"],
            "checkin_at": "2026-03-22T20:15:00+08:00",
            "count_value": 1,
            "duration_minutes": 25,
            "note": "via pat",
        },
        headers=private_pat_headers,
    )
    assert private_checkin_response.status_code == 201
    private_checkin = private_checkin_response.json()
    assert private_checkin["checkin_date"] == "2026-03-22"

    history_response = client.get(
        f"/api/v1/checkins?item_id={private_item['id']}",
        headers=private_pat_headers,
    )
    assert history_response.status_code == 200
    assert history_response.json()["total"] == 1

    token_list_response = client.get("/api/v1/users/me/access-tokens", headers=headers)
    assert token_list_response.status_code == 200
    assert token_list_response.json()["total"] == 2

    revoke_response = client.delete(
        f"/api/v1/users/me/access-tokens/{public_token_response.json()['id']}",
        headers=headers,
    )
    assert revoke_response.status_code == 204

    revoked_me_response = client.get("/api/v1/users/me", headers=public_pat_headers)
    assert revoked_me_response.status_code == 401
