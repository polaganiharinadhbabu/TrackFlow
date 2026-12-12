
from sqlalchemy import (
    Column, Integer, String,
    ForeignKey, DateTime, func
)

from app.database.postgres import Base


class Assignment(Base):

    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        unique=True,
        nullable=False
    )

    partner_id = Column(
        Integer,
        ForeignKey("delivery_partners.id"),
        nullable=False,
        index=True
    )

    status = Column(
        String(30),
        default="assigned",
        nullable=False
    )

    assigned_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    completed_at = Column(DateTime(timezone=True))
