from fastapi import APIRouter

from app.api.v1.endpoints import auth, calendar, checkins, health, items, users

router = APIRouter()
router.include_router(health.router, tags=["health"])
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(users.router, prefix="/users", tags=["users"])
router.include_router(items.router, prefix="/items", tags=["items"])
router.include_router(checkins.router, prefix="/checkins", tags=["checkins"])
router.include_router(calendar.router, prefix="/calendar", tags=["calendar"])
