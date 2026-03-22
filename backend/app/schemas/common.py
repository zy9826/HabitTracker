from datetime import UTC, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, PlainSerializer


def normalize_utc_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def serialize_utc_datetime(value: datetime) -> str:
    return normalize_utc_datetime(value).isoformat().replace("+00:00", "Z")


UTCDateTime = Annotated[datetime, PlainSerializer(serialize_utc_datetime, return_type=str)]


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)
