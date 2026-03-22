from app.core.database import Base, engine


def test_health_requires_initialized_tables(client) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["database"] == "ok"


def test_health_returns_503_when_core_tables_are_missing(client) -> None:
    Base.metadata.drop_all(bind=engine)

    response = client.get("/api/v1/health")

    assert response.status_code == 503
    assert "database not ready" in response.json()["detail"]
