from pydantic import BaseModel, Field

from app.schemas.common import ORMModel, UTCDateTime


class TagBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    color: str | None = Field(default=None, max_length=20)


class TagCreate(TagBase):
    pass


class TagUpdate(TagBase):
    pass


class TagResponse(ORMModel, TagBase):
    id: int
    created_at: UTCDateTime


class TagListResponse(BaseModel):
    items: list[TagResponse]
    total: int
