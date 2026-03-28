from collections.abc import Generator

from fastapi.testclient import TestClient
from sqlalchemy import event

from app.core.database import engine
from tests.conftest import auth_headers


def test_item_list_avoids_per_item_tag_queries(client: TestClient) -> None:
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "item_list_user",
            "password": "secret123",
            "email": "item-list@example.com",
        },
    )
    assert register_response.status_code == 201
    access_token = register_response.json()["access_token"]
    headers = auth_headers(access_token)

    tag_names = ["晨间", "专注", "力量"]
    tag_ids: list[int] = []
    for index, tag_name in enumerate(tag_names, start=1):
        tag_response = client.post(
            "/api/v1/tags",
            json={"name": tag_name, "color": f"#00aa{index:02d}"},
            headers=headers,
        )
        assert tag_response.status_code == 201
        tag_ids.append(tag_response.json()["id"])

    item_specs = [
        ("晨跑", [tag_ids[0], tag_ids[1]]),
        ("力量训练", [tag_ids[2]]),
        ("冥想", []),
    ]
    for name, item_tag_ids in item_specs:
        item_response = client.post(
            "/api/v1/items",
            json={
                "name": name,
                "tag_ids": item_tag_ids,
                "color": "#48c9ff",
                "is_private": False,
            },
            headers=headers,
        )
        assert item_response.status_code == 201

    executed_selects: list[str] = []

    def record_selects(
        _conn,
        _cursor,
        statement: str,
        _parameters,
        _context,
        _executemany,
    ) -> None:
        if statement.lstrip().upper().startswith("SELECT"):
            executed_selects.append(statement)

    event.listen(engine, "before_cursor_execute", record_selects)
    try:
        list_response = client.get("/api/v1/items", headers=headers)
    finally:
        event.remove(engine, "before_cursor_execute", record_selects)

    assert list_response.status_code == 200
    payload = list_response.json()
    assert payload["total"] == 3

    item_by_name = {item["name"]: item for item in payload["items"]}
    assert item_by_name["晨跑"]["tag_names"] == ["晨间", "专注"]
    assert item_by_name["力量训练"]["tag_names"] == ["力量"]
    assert item_by_name["冥想"]["tag_names"] == []

    assert len(executed_selects) == 3
