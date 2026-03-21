from fastapi import APIRouter, Depends, HTTPException, status

from app.api.v1.endpoints.users import CurrentUser, get_privacy_token, is_privacy_unlocked
from app.core.security import create_privacy_token, verify_password
from app.schemas.privacy import (
    PrivacyStatusResponse,
    PrivacyUnlockRequest,
    PrivacyUnlockResponse,
)

router = APIRouter()


@router.get("/status", response_model=PrivacyStatusResponse)
def privacy_status(
    current_user: CurrentUser,
    privacy_token: str | None = Depends(get_privacy_token),
) -> PrivacyStatusResponse:
    return PrivacyStatusResponse(
        privacy_unlocked=is_privacy_unlocked(current_user, privacy_token),
        has_privacy_password=bool(current_user.privacy_password_hash),
    )


@router.post("/unlock", response_model=PrivacyUnlockResponse)
def unlock_privacy(
    payload: PrivacyUnlockRequest,
    current_user: CurrentUser,
) -> PrivacyUnlockResponse:
    if not current_user.privacy_password_hash:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="请先设置隐私密码")
    if not verify_password(payload.privacy_password, current_user.privacy_password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="隐私密码错误")

    return PrivacyUnlockResponse(
        privacy_unlocked=True,
        privacy_token=create_privacy_token(str(current_user.id)),
    )


@router.post("/lock", status_code=status.HTTP_204_NO_CONTENT)
def lock_privacy(current_user: CurrentUser) -> None:
    _ = current_user
