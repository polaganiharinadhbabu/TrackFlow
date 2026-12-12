
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class AssignmentCreate(BaseModel):

    order_id: int = Field(gt=0)

    partner_id: int = Field(gt=0)


class AssignmentResponse(BaseModel):

    id: int
    order_id: int
    partner_id: int
    status: str
    assigned_at: datetime
    completed_at: datetime | None

    model_config = ConfigDict(
        from_attributes=True
    )


class DeliveryStatusUpdate(BaseModel):

    status: Literal[
        "picked_up",
        "out_for_delivery",
        "delivered"
    ]
