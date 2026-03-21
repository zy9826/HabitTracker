from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.users import CurrentUser
from app.core.database import get_db
from app.models.checkin import HabitCheckin
from app.models.item import HabitItem
from app.schemas.checkin import (
    CalendarDayResponse,
    CalendarEvent,
    CalendarRangeResponse,
    ItemCheckinSummary,
)

router = APIRouter()


@router.get("/day", response_model=CalendarDayResponse)
def get_calendar_day(
    current_user: CurrentUser,
    target_date: date = Query(alias="date"),
    db: Session = Depends(get_db),
) -> CalendarDayResponse:
    active_item_count = db.scalar(
        select(func.count(HabitItem.id)).where(
            HabitItem.user_id == current_user.id,
            HabitItem.status == "active",
        )
    ) or 0

    rows = db.execute(
        select(HabitCheckin, HabitItem)
        .join(HabitItem, HabitItem.id == HabitCheckin.item_id)
        .where(
            HabitCheckin.user_id == current_user.id,
            HabitCheckin.checkin_date == target_date,
        )
        .order_by(HabitCheckin.checkin_at.desc())
    ).all()

    item_map: dict[int, ItemCheckinSummary] = {}
    total_checkins = 0

    for checkin, item in rows:
        total_checkins += 1
        if item.id not in item_map:
            item_map[item.id] = ItemCheckinSummary(
                item_id=item.id,
                item_name=item.name,
                category_name=item.category_name,
                color=item.color,
                latest_checkin_at=checkin.checkin_at,
                count_value=checkin.count_value,
                duration_minutes=checkin.duration_minutes,
                note=checkin.note,
            )

    completed_items = list(item_map.values())

    return CalendarDayResponse(
        date=target_date,
        active_item_count=active_item_count,
        completed_item_count=len(completed_items),
        total_checkins=total_checkins,
        completed_items=completed_items,
    )


@router.get("/range", response_model=CalendarRangeResponse)
def get_calendar_range(
    current_user: CurrentUser,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
) -> CalendarRangeResponse:
    rows = db.execute(
        select(
            HabitCheckin.checkin_date,
            HabitItem.id,
            HabitItem.name,
            HabitItem.color,
            func.count(HabitCheckin.id).label("checkin_count"),
        )
        .join(HabitItem, HabitItem.id == HabitCheckin.item_id)
        .where(
            and_(
                HabitCheckin.user_id == current_user.id,
                HabitCheckin.checkin_date >= start_date,
                HabitCheckin.checkin_date <= end_date,
            )
        )
        .group_by(HabitCheckin.checkin_date, HabitItem.id, HabitItem.name, HabitItem.color)
        .order_by(HabitCheckin.checkin_date.asc())
    ).all()

    events = [
        CalendarEvent(
            title=f"{row.name} x{row.checkin_count}",
            start=row.checkin_date.isoformat(),
            color=row.color,
            item_id=row.id,
            count=row.checkin_count,
        )
        for row in rows
    ]

    return CalendarRangeResponse(
        start_date=start_date,
        end_date=end_date,
        events=events,
    )
