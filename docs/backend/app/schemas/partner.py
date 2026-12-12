
from datetime import datetime

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict
)


class PartnerCreate(BaseModel):

    name: str = Field(min_length=2, max_length=100)

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )

    phone: str = Field(
        min_length=10,
        max_length=20
    )

    vehicle_type: str = Field(
        min_length=2,
        max_length=50
    )

    vehicle_number: str = Field(
        min_length=3,
        max_length=30
    )


class PartnerResponse(BaseModel):

    id: int
    user_id: int
    vehicle_type: str
    vehicle_number: str
    is_available: bool
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class AvailabilityUpdate(BaseModel):

    is_available: bool
