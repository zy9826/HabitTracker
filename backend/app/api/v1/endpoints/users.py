from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    create_personal_access_token,
    decode_access_token,
    decode_privacy_token,
    get_personal_access_token_prefix,
    hash_password,
    hash_personal_access_token,
    verify_password,
)
from app.models.access_token import PersonalAccessToken
from app.models.user import User
from app.schemas.access_token import (
    AccessTokenCreateRequest,
    AccessTokenCreateResponse,
    AccessTokenListResponse,
    AccessTokenResponse,
)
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


def _apply_auth_context(
    user: User,
    personal_access_token: PersonalAccessToken | None,
    auth_kind: str,
) -> User:
    setattr(user, "_personal_access_token", personal_access_token)
    setattr(user, "_can_access_private_items", bool(personal_access_token and personal_access_token.can_access_private_items))
    setattr(user, "_auth_kind", auth_kind)
    return user


def _resolve_user_from_personal_access_token(token: str, db: Session) -> User | None:
    token_hash = hash_personal_access_token(token)
    token_prefix = get_personal_access_token_prefix(token)
    personal_access_token = db.scalar(
        select(PersonalAccessToken).where(
            PersonalAccessToken.token_hash == token_hash,
            PersonalAccessToken.token_prefix == token_prefix,
            PersonalAccessToken.revoked_at.is_(None),
        )
    )
    if personal_access_token is None:
        return None

    user = db.get(User, personal_access_token.user_id)
    if user is None:
        return None

    personal_access_token.last_used_at = datetime.now(UTC)
    db.commit()
    db.refresh(personal_access_token)
    return _apply_auth_context(user, personal_access_token, "personal_access_token")


def current_user_dependency(
    token: Annotated[str, Depends(get_bearer_token)],
    db: Session = Depends(get_db),
) -> User:
    try:
        payload = decode_access_token(token)
        if payload.get("kind") != "access":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效登录状态")
        user_id = int(payload["sub"])
        user = db.get(User, user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在")
        return _apply_auth_context(user, None, "session")
    except HTTPException:
        raise
    except (JWTError, KeyError, ValueError):
        user = _resolve_user_from_personal_access_token(token, db)
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效登录状态")
        return user


CurrentUser = Annotated[User, Depends(current_user_dependency)]


def is_personal_access_token_auth(current_user: User) -> bool:
    return getattr(current_user, "_auth_kind", "") == "personal_access_token"


def session_user_dependency(current_user: CurrentUser) -> User:
    if is_personal_access_token_auth(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="个人访问令牌不允许执行此操作",
        )
    return current_user


SessionUser = Annotated[User, Depends(session_user_dependency)]


def get_privacy_token(x_privacy_token: Annotated[str | None, Header()] = None) -> str | None:
    return x_privacy_token


def is_privacy_unlocked(current_user: User, privacy_token: str | None) -> bool:
    if bool(getattr(current_user, "_can_access_private_items", False)):
        return True
    if not privacy_token:
        return False

    try:
        payload = decode_privacy_token(privacy_token)
        return (
            payload.get("kind") == "privacy"
            and int(payload["sub"]) == current_user.id
            and int(payload["privacy_token_version"]) == current_user.privacy_token_version
        )
    except (JWTError, KeyError, ValueError):
        return False


@router.get("/me", response_model=UserResponse)
def read_current_user(current_user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(current_user)


@router.put("/me/privacy-password", status_code=status.HTTP_204_NO_CONTENT)
def update_privacy_password(
    payload: PrivacyPasswordUpdateRequest,
    current_user: SessionUser,
    db: Session = Depends(get_db),
) -> None:
    if current_user.privacy_password_hash:
        if not payload.old_privacy_password:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="请输入旧隐私密码")
        if not verify_password(payload.old_privacy_password, current_user.privacy_password_hash):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="旧隐私密码错误")

    current_user.privacy_password_hash = hash_password(payload.new_privacy_password)
    current_user.privacy_token_version += 1
    db.commit()


@router.get("/me/access-tokens", response_model=AccessTokenListResponse)
def list_access_tokens(
    current_user: SessionUser,
    db: Session = Depends(get_db),
) -> AccessTokenListResponse:
    tokens = db.scalars(
        select(PersonalAccessToken)
        .where(
            PersonalAccessToken.user_id == current_user.id,
            PersonalAccessToken.revoked_at.is_(None),
        )
        .order_by(PersonalAccessToken.created_at.desc())
    ).all()
    items = [AccessTokenResponse.model_validate(token) for token in tokens]
    return AccessTokenListResponse(items=items, total=len(items))


@router.post("/me/access-tokens", response_model=AccessTokenCreateResponse, status_code=status.HTTP_201_CREATED)
def create_access_token_for_user(
    payload: AccessTokenCreateRequest,
    current_user: SessionUser,
    privacy_token: str | None = Depends(get_privacy_token),
    db: Session = Depends(get_db),
) -> AccessTokenCreateResponse:
    if payload.can_access_private_items:
        if not current_user.privacy_password_hash:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="请先设置隐私密码")
        if not is_privacy_unlocked(current_user, privacy_token):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="请先解锁隐私模式")

    raw_token = create_personal_access_token()
    personal_access_token = PersonalAccessToken(
        user_id=current_user.id,
        name=payload.name.strip(),
        token_prefix=get_personal_access_token_prefix(raw_token),
        token_hash=hash_personal_access_token(raw_token),
        can_access_private_items=payload.can_access_private_items,
        note=payload.note,
    )
    db.add(personal_access_token)
    db.commit()
    db.refresh(personal_access_token)
    return AccessTokenCreateResponse(
        id=personal_access_token.id,
        name=personal_access_token.name,
        token=raw_token,
        token_prefix=personal_access_token.token_prefix,
        can_access_private_items=personal_access_token.can_access_private_items,
        note=personal_access_token.note,
        created_at=personal_access_token.created_at,
    )


@router.delete("/me/access-tokens/{token_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_access_token(
    token_id: int,
    current_user: SessionUser,
    db: Session = Depends(get_db),
) -> None:
    token = db.scalar(
        select(PersonalAccessToken).where(
            PersonalAccessToken.id == token_id,
            PersonalAccessToken.user_id == current_user.id,
            PersonalAccessToken.revoked_at.is_(None),
        )
    )
    if token is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="访问令牌不存在")

    token.revoked_at = datetime.now(UTC)
    db.commit()
