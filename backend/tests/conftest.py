from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

from app.core.database import Base, engine
from app.core.rate_limit import rate_limiter
from app.main import app


@pytest.fixture(autouse=True)
def reset_database() -> Generator[None, None, None]:
    rate_limiter.reset_all()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    rate_limiter.reset_all()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client


def auth_headers(access_token: str, privacy_token: str | None = None) -> dict[str, str]:
    headers = {"Authorization": f"Bearer {access_token}"}
    if privacy_token:
        headers["X-Privacy-Token"] = privacy_token
    return headers
