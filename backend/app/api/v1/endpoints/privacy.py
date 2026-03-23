from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.v1.endpoints.users import SessionUser, get_privacy_token, is_privacy_unlocked
from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limiter
from app.core.security import create_privacy_token, verify_password
from app.schemas.privacy import (
    PrivacyStatusResponse,
    PrivacyUnlockRequest,
    PrivacyUnlockResponse,
)

router = APIRouter()


def _build_privacy_unlock_rate_limit_key(request: Request, current_user_id: int) -> str:
    client_host = request.client.host if request.client else "unknown"
    return f"privacy-unlock:{client_host}:{current_user_id}"


@router.get("/status", response_model=PrivacyStatusResponse)
def privacy_status(
    current_user: SessionUser,
    privacy_token: str | None = Depends(get_privacy_token),
) -> PrivacyStatusResponse:
    return PrivacyStatusResponse(
        privacy_unlocked=is_privacy_unlocked(current_user, privacy_token),
        has_privacy_password=bool(current_user.privacy_password_hash),
    )


@router.post("/unlock", response_model=PrivacyUnlockResponse)
def unlock_privacy(
    payload: PrivacyUnlockRequest,
    current_user: SessionUser,
    request: Request,
) -> PrivacyUnlockResponse:
    rate_limit_key = _build_privacy_unlock_rate_limit_key(request, current_user.id)
    retry_after = rate_limiter.hit(
        key=rate_limit_key,
        limit=settings.privacy_unlock_rate_limit_max_attempts,
        window_seconds=settings.privacy_unlock_rate_limit_window_seconds,
    )
    if retry_after is not None:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="隐私密码连续校验失败次数过多，请稍后再试",
            headers={"Retry-After": str(retry_after)},
        )

    if not current_user.privacy_password_hash:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="请先设置隐私密码")
    if not verify_password(payload.privacy_password, current_user.privacy_password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="隐私密码错误")

    rate_limiter.reset(rate_limit_key)

    return PrivacyUnlockResponse(
        privacy_unlocked=True,
        privacy_token=create_privacy_token(str(current_user.id), current_user.privacy_token_version),
    )


@router.post("/lock", status_code=status.HTTP_204_NO_CONTENT)
def lock_privacy(
    current_user: SessionUser,
    db: Session = Depends(get_db),
) -> None:
    current_user.privacy_token_version += 1
    db.commit()
