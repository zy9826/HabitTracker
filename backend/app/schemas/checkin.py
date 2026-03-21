from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class CheckinCreate(BaseModel):
    item_id: int
    checkin_at: datetime
    count_value: int | None = Field(default=None, gt=0)
    duration_minutes: int | None = Field(default=None, gt=0)
    note: str | None = Field(default=None, max_length=1000)


class CheckinResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    checkin_at: datetime
    checkin_date: date
    count_value: int | None = None
    duration_minutes: int | None = None
    note: str | None = None


class CheckinListResponse(BaseModel):
    items: list[CheckinResponse]
    total: int


class ItemCheckinSummary(BaseModel):
    item_id: int
    item_name: str
    category_name: str | None = None
    color: str
    latest_checkin_at: datetime
    count_value: int | None = None
    duration_minutes: int | None = None
    note: str | None = None


class CalendarDayResponse(BaseModel):
    date: date
    active_item_count: int
    completed_item_count: int
    total_checkins: int
    completed_items: list[ItemCheckinSummary]


class CalendarEvent(BaseModel):
    title: str
    start: str
    color: str
    item_id: int
    count: int


class CalendarRangeResponse(BaseModel):
    start_date: date
    end_date: date
    events: list[CalendarEvent]
