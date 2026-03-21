from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.users import CurrentUser
from app.core.database import get_db
from app.models.category import Category
from app.models.item import HabitItem
from app.models.item_tag import HabitItemTag
from app.models.tag import Tag
from app.schemas.item import ItemCreate, ItemListResponse, ItemSummary, ItemUpdate

router = APIRouter()


def _resolve_category(
    db: Session,
    current_user_id: int,
    category_id: int | None,
) -> Category | None:
    if category_id is None:
        return None

    category = db.scalar(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user_id,
        )
    )
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="分类不存在")
    return category


def _resolve_tags(
    db: Session,
    current_user_id: int,
    tag_ids: list[int],
) -> list[Tag]:
    if not tag_ids:
        return []

    tags = db.scalars(
        select(Tag).where(
            Tag.user_id == current_user_id,
            Tag.id.in_(tag_ids),
        )
    ).all()
    if len(tags) != len(set(tag_ids)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="标签不存在")
    return tags


def _serialize_item(db: Session, item: HabitItem) -> ItemSummary:
    relations = db.execute(
        select(HabitItemTag.tag_id, Tag.name)
        .join(Tag, Tag.id == HabitItemTag.tag_id)
        .where(HabitItemTag.item_id == item.id)
    ).all()

    return ItemSummary(
        id=item.id,
        name=item.name,
        description=item.description,
        category_id=item.category_id,
        category_name=item.category_name,
        tag_ids=[row.tag_id for row in relations],
        tag_names=[row.name for row in relations],
        color=item.color,
        is_private=item.is_private,
        status=item.status,
        created_at=item.created_at,
    )


def _replace_item_tags(db: Session, item_id: int, tags: list[Tag]) -> None:
    db.query(HabitItemTag).filter(HabitItemTag.item_id == item_id).delete()
    for tag in tags:
        db.add(HabitItemTag(item_id=item_id, tag_id=tag.id))


@router.get("", response_model=ItemListResponse)
def list_items(current_user: CurrentUser, db: Session = Depends(get_db)) -> ItemListResponse:
    items = db.scalars(
        select(HabitItem).where(HabitItem.user_id == current_user.id).order_by(HabitItem.created_at.desc())
    ).all()
    summaries = [_serialize_item(db, item) for item in items]
    return ItemListResponse(items=summaries, total=len(summaries))


@router.post("", response_model=ItemSummary, status_code=status.HTTP_201_CREATED)
def create_item(
    payload: ItemCreate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> ItemSummary:
    category = _resolve_category(db, current_user.id, payload.category_id)
    tags = _resolve_tags(db, current_user.id, payload.tag_ids)

    item = HabitItem(
        user_id=current_user.id,
        name=payload.name,
        description=payload.description,
        category_id=category.id if category else None,
        category_name=category.name if category else payload.category_name,
        color=payload.color,
        is_private=payload.is_private,
        status="active",
    )
    db.add(item)
    db.commit()
    db.refresh(item)

    _replace_item_tags(db, item.id, tags)
    db.commit()
    db.refresh(item)
    return _serialize_item(db, item)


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

    category = _resolve_category(db, current_user.id, payload.category_id)
    tags = _resolve_tags(db, current_user.id, payload.tag_ids)

    item.name = payload.name
    item.description = payload.description
    item.category_id = category.id if category else None
    item.category_name = category.name if category else payload.category_name
    item.color = payload.color
    item.is_private = payload.is_private
    _replace_item_tags(db, item.id, tags)
    db.commit()
    db.refresh(item)
    return _serialize_item(db, item)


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
    return _serialize_item(db, item)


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
    return _serialize_item(db, item)
