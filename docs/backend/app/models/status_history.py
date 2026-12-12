
from sqlalchemy import (
    Column, Integer, String,
    ForeignKey, DateTime, func
)

from app.database.postgres import Base


class StatusHistory(Base):

    __tablename__ = "status_history"

    id = Column(Integer, primary_key=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False,
        index=True
    )

    old_status = Column(String(30))

    new_status = Column(String(30), nullable=False)

    updated_by = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    timestamp = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
