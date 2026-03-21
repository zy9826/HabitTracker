from pydantic import BaseModel, Field


class PrivacyPasswordUpdateRequest(BaseModel):
    old_privacy_password: str | None = Field(default=None, min_length=6, max_length=128)
    new_privacy_password: str = Field(min_length=6, max_length=128)


class PrivacyUnlockRequest(BaseModel):
    privacy_password: str = Field(min_length=6, max_length=128)


class PrivacyStatusResponse(BaseModel):
    privacy_unlocked: bool
    has_privacy_password: bool


class PrivacyUnlockResponse(BaseModel):
    privacy_unlocked: bool
    privacy_token: str
