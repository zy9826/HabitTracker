from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.users import CurrentUser
from app.core.database import get_db
from app.models.item import HabitItem
from app.schemas.item import ItemCreate, ItemListResponse, ItemSummary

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
