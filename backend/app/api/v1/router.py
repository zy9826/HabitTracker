from fastapi import APIRouter

from app.api.v1.endpoints import auth, calendar, categories, checkins, health, items, privacy, tags, users

router = APIRouter()
router.include_router(health.router, tags=["health"])
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(users.router, prefix="/users", tags=["users"])
router.include_router(privacy.router, prefix="/privacy", tags=["privacy"])
router.include_router(items.router, prefix="/items", tags=["items"])
router.include_router(categories.router, prefix="/categories", tags=["categories"])
router.include_router(tags.router, prefix="/tags", tags=["tags"])
router.include_router(checkins.router, prefix="/checkins", tags=["checkins"])
router.include_router(calendar.router, prefix="/calendar", tags=["calendar"])
