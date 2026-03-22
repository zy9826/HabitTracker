from fastapi import APIRouter, HTTPException, status
from sqlalchemy import inspect
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.database import engine

router = APIRouter()
REQUIRED_TABLES = {"users", "habit_items"}


@router.get("/health")
def health_check() -> dict[str, str]:
    try:
        available_tables = set(inspect(engine).get_table_names())
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="database unavailable",
        ) from exc

    missing_tables = sorted(REQUIRED_TABLES - available_tables)
    if missing_tables:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"database not ready: missing tables {', '.join(missing_tables)}",
        )

    return {
        "status": "ok",
        "environment": settings.app_env,
        "database": "ok",
    }
