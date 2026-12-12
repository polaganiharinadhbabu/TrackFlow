
from sqlalchemy import (
    Column, Integer, String,
    Numeric, ForeignKey, CheckConstraint
)

from app.database.postgres import Base


class OrderItem(Base):

    __tablename__ = "order_items"

    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="check_item_quantity"
        ),
        CheckConstraint(
            "price >= 0",
            name="check_item_price"
        ),
    )

    id = Column(Integer, primary_key=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False,
        index=True
    )

    item_name = Column(String(200), nullable=False)

    quantity = Column(Integer, nullable=False)

    price = Column(Numeric(10, 2), nullable=False)
