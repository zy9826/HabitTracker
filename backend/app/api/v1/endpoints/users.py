from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token, decode_privacy_token, hash_password, verify_password
from app.models.user import User
from app.schemas.auth import UserResponse
from app.schemas.privacy import PrivacyPasswordUpdateRequest

router = APIRouter()


def get_bearer_token(authorization: Annotated[str | None, Header()] = None) -> str:
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="缺少认证信息")

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="认证格式错误")
    return token


def current_user_dependency(
    token: Annotated[str, Depends(get_bearer_token)],
    db: Session = Depends(get_db),
) -> User:
    try:
        payload = decode_access_token(token)
        if payload.get("kind") != "access":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效登录状态")
        user_id = int(payload["sub"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效登录状态")

    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在")
    return user


CurrentUser = Annotated[User, Depends(current_user_dependency)]


def get_privacy_token(x_privacy_token: Annotated[str | None, Header()] = None) -> str | None:
    return x_privacy_token


def is_privacy_unlocked(current_user: User, privacy_token: str | None) -> bool:
    if not privacy_token:
        return False

    try:
        payload = decode_privacy_token(privacy_token)
        return payload.get("kind") == "privacy" and int(payload["sub"]) == current_user.id
    except (JWTError, KeyError, ValueError):
        return False


@router.get("/me", response_model=UserResponse)
def read_current_user(current_user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(current_user)


@router.put("/me/privacy-password", status_code=status.HTTP_204_NO_CONTENT)
def update_privacy_password(
    payload: PrivacyPasswordUpdateRequest,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> None:
    if current_user.privacy_password_hash:
        if not payload.old_privacy_password:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="请输入旧隐私密码")
        if not verify_password(payload.old_privacy_password, current_user.privacy_password_hash):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="旧隐私密码错误")

    current_user.privacy_password_hash = hash_password(payload.new_privacy_password)
    db.commit()
