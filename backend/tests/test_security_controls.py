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


def test_unsafe_default_jwt_secret_is_rejected_outside_local_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "jwt_secret_key", DEFAULT_JWT_SECRET)

    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        ensure_safe_jwt_settings()
