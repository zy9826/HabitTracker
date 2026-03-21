from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.users import CurrentUser
from app.core.database import get_db
from app.models.item import HabitItem
from app.schemas.item import ItemCreate, ItemListResponse, ItemSummary, ItemUpdate

router = APIRouter()


@router.get("", response_model=ItemListResponse)
def list_items(current_user: CurrentUser, db: Session = Depends(get_db)) -> ItemListResponse:
    items = db.scalars(
        select(HabitItem).where(HabitItem.user_id == current_user.id).order_by(HabitItem.created_at.desc())
    ).all()
    summaries = [ItemSummary.model_validate(item) for item in items]
    return ItemListResponse(items=summaries, total=len(summaries))


@router.post("", response_model=ItemSummary, status_code=status.HTTP_201_CREATED)
def create_item(
    payload: ItemCreate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> ItemSummary:
    item = HabitItem(
        user_id=current_user.id,
        name=payload.name,
        description=payload.description,
        category_name=payload.category_name,
        color=payload.color,
        is_private=payload.is_private,
        status="active",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return ItemSummary.model_validate(item)


@router.put("/{item_id}", response_model=ItemSummary)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> ItemSummary:
    item = db.scalar(
        select(HabitItem).where(
            HabitItem.id == item_id,
            HabitItem.user_id == current_user.id,
        )
    )
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="事项不存在")

    item.name = payload.name
    item.description = payload.description
    item.category_name = payload.category_name
    item.color = payload.color
    item.is_private = payload.is_private
    db.commit()
    db.refresh(item)
    return ItemSummary.model_validate(item)


@router.patch("/{item_id}/archive", response_model=ItemSummary)
def archive_item(
    item_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> ItemSummary:
    item = db.scalar(
        select(HabitItem).where(
            HabitItem.id == item_id,
            HabitItem.user_id == current_user.id,
        )
    )
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="事项不存在")

    item.status = "archived"
    db.commit()
    db.refresh(item)
    return ItemSummary.model_validate(item)


@router.patch("/{item_id}/activate", response_model=ItemSummary)
def activate_item(
    item_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> ItemSummary:
    item = db.scalar(
        select(HabitItem).where(
            HabitItem.id == item_id,
            HabitItem.user_id == current_user.id,
        )
    )
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="事项不存在")

    item.status = "active"
    db.commit()
    db.refresh(item)
    return ItemSummary.model_validate(item)
