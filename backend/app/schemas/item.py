from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ItemSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None = None
    category_id: int | None = None
    category_name: str | None = None
    tag_ids: list[int] = []
    tag_names: list[str] = []
    color: str
    is_private: bool
    status: str
    created_at: datetime


class ItemCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    category_id: int | None = None
    category_name: str | None = Field(default=None, max_length=50)
    tag_ids: list[int] = Field(default_factory=list)
    color: str = Field(default="#48c9ff", min_length=4, max_length=20)
    is_private: bool = False


class ItemUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    category_id: int | None = None
    category_name: str | None = Field(default=None, max_length=50)
    tag_ids: list[int] = Field(default_factory=list)
    color: str = Field(default="#48c9ff", min_length=4, max_length=20)
    is_private: bool = False


class ItemListResponse(BaseModel):
    items: list[ItemSummary]
    total: int
