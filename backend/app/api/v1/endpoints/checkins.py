from datetime import UTC

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.users import CurrentUser, get_privacy_token, is_privacy_unlocked
from app.core.database import get_db
from app.models.checkin import HabitCheckin
from app.models.item import HabitItem
from app.schemas.checkin import CheckinCreate, CheckinListResponse, CheckinResponse

router = APIRouter()


def _get_owned_item(db: Session, current_user_id: int, item_id: int) -> HabitItem | None:
    return db.scalar(
        select(HabitItem).where(
            HabitItem.id == item_id,
            HabitItem.user_id == current_user_id,
        )
    )


def _ensure_item_visible(item: HabitItem, privacy_unlocked: bool) -> None:
    if item.is_private and not privacy_unlocked:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="事项不存在")


@router.post("", response_model=CheckinResponse, status_code=status.HTTP_201_CREATED)
def create_checkin(
    payload: CheckinCreate,
    current_user: CurrentUser,
    privacy_token: str | None = Depends(get_privacy_token),
    db: Session = Depends(get_db),
) -> CheckinResponse:
    item = _get_owned_item(db, current_user.id, payload.item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="事项不存在")

    _ensure_item_visible(item, is_privacy_unlocked(current_user, privacy_token))
    normalized_checkin_at = (
        payload.checkin_at.astimezone(UTC)
        if payload.checkin_at.tzinfo
        else payload.checkin_at.replace(tzinfo=UTC)
    )
    checkin_date = payload.checkin_at.date()

    checkin = HabitCheckin(
        user_id=current_user.id,
        item_id=payload.item_id,
        checkin_at=normalized_checkin_at,
        checkin_date=checkin_date,
        count_value=payload.count_value,
        duration_minutes=payload.duration_minutes,
        note=payload.note,
    )
    db.add(checkin)
    db.commit()
    db.refresh(checkin)
    return CheckinResponse.model_validate(checkin)


@router.get("", response_model=CheckinListResponse)
def list_checkins(
    item_id: int,
    current_user: CurrentUser,
    privacy_token: str | None = Depends(get_privacy_token),
    db: Session = Depends(get_db),
) -> CheckinListResponse:
    item = _get_owned_item(db, current_user.id, item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="事项不存在")

    _ensure_item_visible(item, is_privacy_unlocked(current_user, privacy_token))
    checkins = db.scalars(
        select(HabitCheckin)
        .where(
            HabitCheckin.user_id == current_user.id,
            HabitCheckin.item_id == item_id,
        )
        .order_by(HabitCheckin.checkin_at.desc())
    ).all()

    items = [CheckinResponse.model_validate(checkin) for checkin in checkins]
    return CheckinListResponse(items=items, total=len(items))


@router.delete("/{checkin_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_checkin(
    checkin_id: int,
    current_user: CurrentUser,
    privacy_token: str | None = Depends(get_privacy_token),
    db: Session = Depends(get_db),
) -> None:
    row = db.execute(
        select(HabitCheckin, HabitItem)
        .join(HabitItem, HabitItem.id == HabitCheckin.item_id)
        .where(
            HabitCheckin.id == checkin_id,
            HabitCheckin.user_id == current_user.id,
            HabitItem.user_id == current_user.id,
        )
    ).first()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="打卡记录不存在")

    checkin, item = row
    _ensure_item_visible(item, is_privacy_unlocked(current_user, privacy_token))
    db.delete(checkin)
    db.commit()
