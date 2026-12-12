
from sqlalchemy import (
    Column, Integer, String,
    Boolean, ForeignKey, DateTime, func
)

from app.database.postgres import Base


class DeliveryPartner(Base):

    __tablename__ = "delivery_partners"

    id = Column(Integer, primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    vehicle_type = Column(String(50), nullable=False)

    vehicle_number = Column(String(30), nullable=False)

    is_available = Column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
