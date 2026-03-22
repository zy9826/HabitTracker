from pydantic import BaseModel, Field

from app.schemas.common import ORMModel, UTCDateTime


class AccessTokenCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    can_access_private_items: bool = False
    note: str | None = Field(default=None, max_length=1000)


class AccessTokenCreateResponse(BaseModel):
    id: int
    name: str
    token: str
    token_prefix: str
    can_access_private_items: bool
    note: str | None = None
    created_at: UTCDateTime


class AccessTokenResponse(ORMModel):
    id: int
    name: str
    token_prefix: str
    can_access_private_items: bool
    note: str | None = None
    last_used_at: UTCDateTime | None = None
    revoked_at: UTCDateTime | None = None
    created_at: UTCDateTime


class AccessTokenListResponse(BaseModel):
    items: list[AccessTokenResponse]
    total: int
