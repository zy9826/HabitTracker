from pydantic import BaseModel, Field

from app.schemas.common import ORMModel, UTCDateTime


class CategoryBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    color: str | None = Field(default=None, max_length=20)
    sort_order: int = 0


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(CategoryBase):
    pass


class CategoryResponse(ORMModel, CategoryBase):
    id: int
    created_at: UTCDateTime


class CategoryListResponse(BaseModel):
    items: list[CategoryResponse]
    total: int
