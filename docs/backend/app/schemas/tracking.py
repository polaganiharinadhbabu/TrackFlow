
from datetime import datetime

from pydantic import BaseModel, Field


class LocationUpdate(BaseModel):

    order_id: int = Field(gt=0)

    latitude: float = Field(
        ge=-90,
        le=90
    )

    longitude: float = Field(
        ge=-180,
        le=180
    )

    speed: float | None = Field(
        default=None,
        ge=0,
        le=300
    )

    accuracy: float | None = Field(
        default=None,
        ge=0
    )


class LocationResponse(BaseModel):

    id: str

    order_id: int

    partner_id: int

    latitude: float

    longitude: float

    speed: float | None

    accuracy: float | None

    timestamp: datetime
