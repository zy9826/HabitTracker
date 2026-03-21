from datetime import UTC

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.users import CurrentUser
from app.core.database import get_db
from app.models.checkin import HabitCheckin
from app.models.item import HabitItem
from app.schemas.checkin import CheckinCreate, CheckinListResponse, CheckinResponse

router = APIRouter()


@router.post("", response_model=CheckinResponse, status_code=status.HTTP_201_CREATED)
def create_checkin(
    payload: CheckinCreate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
) -> CheckinResponse:
    item = db.scalar(
        select(HabitItem).where(
            HabitItem.id == payload.item_id,
            HabitItem.user_id == current_user.id,
        )
    )
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="事项不存在")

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
    db: Session = Depends(get_db),
) -> CheckinListResponse:
    item = db.scalar(
        select(HabitItem).where(
            HabitItem.id == item_id,
            HabitItem.user_id == current_user.id,
        )
    )
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="事项不存在")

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
    db: Session = Depends(get_db),
) -> None:
    checkin = db.scalar(
        select(HabitCheckin).where(
            HabitCheckin.id == checkin_id,
            HabitCheckin.user_id == current_user.id,
        )
    )
    if checkin is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="打卡记录不存在")

    db.delete(checkin)
    db.commit()
