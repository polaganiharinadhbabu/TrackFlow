
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict


class OrderItemCreate(BaseModel):

    item_name: str = Field(
        min_length=1,
        max_length=200
    )

    quantity: int = Field(gt=0, le=1000)

    price: Decimal = Field(
        ge=0,
        max_digits=10,
        decimal_places=2
    )


class OrderCreate(BaseModel):

    pickup_address: str = Field(
        min_length=5,
        max_length=1000
    )

    delivery_address: str = Field(
        min_length=5,
        max_length=1000
    )

    items: list[OrderItemCreate] = Field(
        min_length=1,
        max_length=100
    )


class OrderItemResponse(BaseModel):

    id: int
    item_name: str
    quantity: int
    price: Decimal

    model_config = ConfigDict(
        from_attributes=True
    )


class OrderResponse(BaseModel):

    id: int
    customer_id: int

    pickup_address: str
    delivery_address: str

    total_amount: Decimal
    status: str

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class OrderDetailResponse(OrderResponse):

    items: list[OrderItemResponse]


class StatusHistoryResponse(BaseModel):

    id: int
    order_id: int

    old_status: str | None
    new_status: str

    updated_by: int
    timestamp: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
