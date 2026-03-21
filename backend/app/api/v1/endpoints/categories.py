from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.users import CurrentUser
from app.core.database import get_db
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryListResponse, CategoryResponse, CategoryUpdate

router = APIRouter()


@router.get("", response_model=CategoryListResponse)
def list_categories(current_user: CurrentUser, db: Session = Depends(get_db)) -> CategoryListResponse:
    categories = db.scalars(
        select(Category)
        .where(Category.user_id == current_user.id)
        .order_by(Category.sort_order.asc(), Category.created_at.desc())
    ).all()
    items = [CategoryResponse.model_validate(category) for category in categories]
    return CategoryListResponse(items=items, total=len(items))


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> CategoryResponse:
    category = Category(
        user_id=current_user.id,
        name=payload.name,
        color=payload.color,
        sort_order=payload.sort_order,
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return CategoryResponse.model_validate(category)


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> CategoryResponse:
    category = db.scalar(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user.id,
        )
    )
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="分类不存在")

    category.name = payload.name
    category.color = payload.color
    category.sort_order = payload.sort_order
    db.commit()
    db.refresh(category)
    return CategoryResponse.model_validate(category)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> None:
    category = db.scalar(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user.id,
        )
    )
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="分类不存在")

    db.delete(category)
    db.commit()
