import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.security import DEFAULT_JWT_SECRET, ensure_safe_jwt_settings


def test_register_rejects_duplicate_email_with_409(client: TestClient) -> None:
    first_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "first_user",
            "password": "secret123",
            "email": "duplicate@example.com",
        },
    )
    assert first_response.status_code == 201

    second_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "second_user",
            "password": "secret123",
            "email": "duplicate@example.com",
        },
    )
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "邮箱已存在"


def test_login_rate_limit_returns_429_after_repeated_failures(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "rate_limit_user",
            "password": "secret123",
        },
    )

    for _ in range(settings.login_rate_limit_max_attempts):
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "rate_limit_user",
                "password": "wrong-password",
            },
        )
        assert response.status_code == 401

    blocked_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "rate_limit_user",
            "password": "wrong-password",
        },
    )
    assert blocked_response.status_code == 429
    assert blocked_response.json()["detail"] == "登录失败次数过多，请稍后再试"


def test_privacy_unlock_rate_limit_returns_429_after_repeated_failures(client: TestClient) -> None:
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "privacy_rate_user",
            "password": "secret123",
        },
    )
    access_token = register_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    set_password_response = client.put(
        "/api/v1/users/me/privacy-password",
        json={"new_privacy_password": "privacy123"},
        headers=headers,
    )
    assert set_password_response.status_code == 204

    for _ in range(settings.privacy_unlock_rate_limit_max_attempts):
        response = client.post(
            "/api/v1/privacy/unlock",
            json={"privacy_password": "wrong-password"},
            headers=headers,
        )
        assert response.status_code == 401

    blocked_response = client.post(
        "/api/v1/privacy/unlock",
        json={"privacy_password": "wrong-password"},
        headers=headers,
    )
    assert blocked_response.status_code == 429
    assert blocked_response.json()["detail"] == "隐私密码连续校验失败次数过多，请稍后再试"


def test_privacy_lock_invalidates_existing_privacy_token(client: TestClient) -> None:
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "privacy_lock_user",
            "password": "secret123",
        },
    )
    access_token = register_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    set_password_response = client.put(
        "/api/v1/users/me/privacy-password",
        json={"new_privacy_password": "privacy123"},
        headers=headers,
    )
    assert set_password_response.status_code == 204

    unlock_response = client.post(
        "/api/v1/privacy/unlock",
        json={"privacy_password": "privacy123"},
        headers=headers,
    )
    assert unlock_response.status_code == 200
    privacy_token = unlock_response.json()["privacy_token"]
    unlocked_headers = {
        "Authorization": f"Bearer {access_token}",
        "X-Privacy-Token": privacy_token,
    }

    status_response = client.get("/api/v1/privacy/status", headers=unlocked_headers)
    assert status_response.status_code == 200
    assert status_response.json()["privacy_unlocked"] is True

    lock_response = client.post("/api/v1/privacy/lock", headers=headers)
    assert lock_response.status_code == 204

    post_lock_status_response = client.get("/api/v1/privacy/status", headers=unlocked_headers)
    assert post_lock_status_response.status_code == 200
    assert post_lock_status_response.json()["privacy_unlocked"] is False


def test_updating_privacy_password_invalidates_existing_privacy_token(client: TestClient) -> None:
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "privacy_password_user",
            "password": "secret123",
        },
    )
    access_token = register_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    first_password_response = client.put(
        "/api/v1/users/me/privacy-password",
        json={"new_privacy_password": "privacy123"},
        headers=headers,
    )
    assert first_password_response.status_code == 204

    unlock_response = client.post(
        "/api/v1/privacy/unlock",
        json={"privacy_password": "privacy123"},
        headers=headers,
    )
    assert unlock_response.status_code == 200
    privacy_token = unlock_response.json()["privacy_token"]
    unlocked_headers = {
        "Authorization": f"Bearer {access_token}",
        "X-Privacy-Token": privacy_token,
    }

    update_password_response = client.put(
        "/api/v1/users/me/privacy-password",
        json={
            "old_privacy_password": "privacy123",
            "new_privacy_password": "privacy456",
        },
        headers=headers,
    )
    assert update_password_response.status_code == 204

    status_response = client.get("/api/v1/privacy/status", headers=unlocked_headers)
    assert status_response.status_code == 200
    assert status_response.json()["privacy_unlocked"] is False


def test_private_pat_requires_unlocked_privacy_mode(client: TestClient) -> None:
    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "private_pat_user",
            "password": "secret123",
        },
    )
    access_token = register_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    set_password_response = client.put(
        "/api/v1/users/me/privacy-password",
        json={"new_privacy_password": "privacy123"},
        headers=headers,
    )
    assert set_password_response.status_code == 204

    blocked_response = client.post(
        "/api/v1/users/me/access-tokens",
        json={
            "name": "private-script",
            "can_access_private_items": True,
        },
        headers=headers,
    )
    assert blocked_response.status_code == 403
    assert blocked_response.json()["detail"] == "请先解锁隐私模式"

    unlock_response = client.post(
        "/api/v1/privacy/unlock",
        json={"privacy_password": "privacy123"},
        headers=headers,
    )
    assert unlock_response.status_code == 200
    unlocked_headers = {
        "Authorization": f"Bearer {access_token}",
        "X-Privacy-Token": unlock_response.json()["privacy_token"],
    }

    create_response = client.post(
        "/api/v1/users/me/access-tokens",
        json={
            "name": "private-script",
            "can_access_private_items": True,
        },
        headers=unlocked_headers,
    )
    assert create_response.status_code == 201
    assert create_response.json()["can_access_private_items"] is True


def test_login_rate_limit_does_not_block_different_case_username(client: TestClient) -> None:
    alice_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "Alice",
            "password": "secret123",
        },
    )
    assert alice_response.status_code == 201

    lower_alice_response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "alice",
            "password": "secret123",
        },
    )
    assert lower_alice_response.status_code == 201

    for _ in range(settings.login_rate_limit_max_attempts):
        failed_response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "Alice",
                "password": "wrong-password",
            },
        )
        assert failed_response.status_code == 401

    other_user_login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "alice",
            "password": "secret123",
        },
    )
    assert other_user_login_response.status_code == 200
    assert other_user_login_response.json()["user"]["username"] == "alice"


def test_unsafe_default_jwt_secret_is_rejected_outside_local_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "jwt_secret_key", DEFAULT_JWT_SECRET)

    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        ensure_safe_jwt_settings()
