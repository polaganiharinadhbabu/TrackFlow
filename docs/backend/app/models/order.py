
from sqlalchemy import (
    Column, Integer, String, Text,
    Numeric, DateTime, ForeignKey,
    CheckConstraint, func
)

from app.database.postgres import Base


class Order(Base):

    __tablename__ = "orders"

    __table_args__ = (
        CheckConstraint(
            "total_amount >= 0",
            name="check_order_amount"
        ),
        CheckConstraint(
            "status IN ('pending', 'confirmed', "
            "'assigned', 'picked_up', "
            "'out_for_delivery', 'delivered', 'cancelled')",
            name="check_order_status"
        ),
    )

    id = Column(Integer, primary_key=True)

    customer_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    pickup_address = Column(Text, nullable=False)

    delivery_address = Column(Text, nullable=False)

    total_amount = Column(
        Numeric(10, 2),
        nullable=False
    )

    status = Column(
        String(30),
        default="pending",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
