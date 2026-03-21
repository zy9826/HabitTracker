from fastapi.testclient import TestClient

from tests.conftest import auth_headers


def test_category_and_tag_integrity(client: TestClient) -> None:
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "cat_tag_user",
            "password": "secret123",
            "email": "ct@example.com",
        },
    )
    assert register_response.status_code == 201
    access_token = register_response.json()["access_token"]
    headers = auth_headers(access_token)

    category_response = client.post(
        "/api/v1/categories",
        json={"name": "健康", "color": "#00aaee", "sort_order": 1},
        headers=headers,
    )
    assert category_response.status_code == 201
    category_id = category_response.json()["id"]

    duplicate_category = client.post(
        "/api/v1/categories",
        json={"name": "健康", "color": "#00aaee", "sort_order": 2},
        headers=headers,
    )
    assert duplicate_category.status_code == 409

    tag_response = client.post(
        "/api/v1/tags",
        json={"name": "晨间", "color": "#22cc88"},
        headers=headers,
    )
    assert tag_response.status_code == 201
    tag_id = tag_response.json()["id"]

    duplicate_tag = client.post(
        "/api/v1/tags",
        json={"name": "晨间", "color": "#22cc88"},
        headers=headers,
    )
    assert duplicate_tag.status_code == 409

    item_response = client.post(
        "/api/v1/items",
        json={
            "name": "晨跑",
            "category_id": category_id,
            "tag_ids": [tag_id],
            "color": "#ffaa00",
            "is_private": False,
        },
        headers=headers,
    )
    assert item_response.status_code == 201
    item_id = item_response.json()["id"]

    rename_category = client.put(
        f"/api/v1/categories/{category_id}",
        json={"name": "运动健康", "color": "#00aaee", "sort_order": 1},
        headers=headers,
    )
    assert rename_category.status_code == 200

    items_after_rename = client.get("/api/v1/items", headers=headers)
    assert items_after_rename.status_code == 200
    renamed_item = next(item for item in items_after_rename.json()["items"] if item["id"] == item_id)
    assert renamed_item["category_name"] == "运动健康"

    delete_tag_response = client.delete(f"/api/v1/tags/{tag_id}", headers=headers)
    assert delete_tag_response.status_code == 204

    items_after_tag_delete = client.get("/api/v1/items", headers=headers)
    assert items_after_tag_delete.status_code == 200
    tag_deleted_item = next(item for item in items_after_tag_delete.json()["items"] if item["id"] == item_id)
    assert tag_deleted_item["tag_ids"] == []
    assert tag_deleted_item["tag_names"] == []

    delete_category_response = client.delete(f"/api/v1/categories/{category_id}", headers=headers)
    assert delete_category_response.status_code == 204

    items_after_category_delete = client.get("/api/v1/items", headers=headers)
    assert items_after_category_delete.status_code == 200
    category_deleted_item = next(
        item for item in items_after_category_delete.json()["items"] if item["id"] == item_id
    )
    assert category_deleted_item["category_id"] is None
    assert category_deleted_item["category_name"] is None
