
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.status_history import StatusHistory
from app.models.notification import Notification
from app.models.user import User
from app.models.assignment import Assignment
from app.models.delivery_partner import DeliveryPartner

from app.schemas.order import (
    OrderCreate,
    OrderResponse,
    OrderDetailResponse
)


def add_status_history(
    db: Session,
    order_id: int,
    old_status: str | None,
    new_status: str,
    user_id: int
):

    history = StatusHistory(
        order_id=order_id,
        old_status=old_status,
        new_status=new_status,
        updated_by=user_id
    )

    db.add(history)


def create_order(
    data: OrderCreate,
    user: User,
    db: Session
):

    total_amount = sum(
        (
            item.price * item.quantity
            for item in data.items
        ),
        Decimal("0.00")
    )

    if total_amount > Decimal("99999999.99"):
        raise HTTPException(
            status_code=400,
            detail="Order amount exceeds limit"
        )

    try:

        order = Order(
            customer_id=user.id,
            pickup_address=data.pickup_address,
            delivery_address=data.delivery_address,
            total_amount=total_amount,
            status="pending"
        )

        db.add(order)
        db.flush()

        for item in data.items:

            order_item = OrderItem(
                order_id=order.id,
                item_name=item.item_name,
                quantity=item.quantity,
                price=item.price
            )

            db.add(order_item)

        add_status_history(
            db,
            order.id,
            None,
            "pending",
            user.id
        )

        db.add(Notification(
            user_id=user.id,
            title="Order Placed",
            message=f"Order #{order.id} has been placed."
        ))

        db.commit()
        db.refresh(order)

        return order

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to create order"
        )


def get_orders(
    user: User,
    db: Session,
    skip: int = 0,
    limit: int = 20
):

    query = db.query(Order)

    if user.role == "customer":

        query = query.filter(
            Order.customer_id == user.id
        )

    elif user.role == "partner":

        query = query.join(
            Assignment,
            Assignment.order_id == Order.id
        ).join(
            DeliveryPartner,
            DeliveryPartner.id == Assignment.partner_id
        ).filter(
            DeliveryPartner.user_id == user.id
        )

    elif user.role != "admin":

        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return (
        query.order_by(Order.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_order_by_id(
    order_id: int,
    user: User,
    db: Session,
    lock: bool = False
):

    query = db.query(Order).filter(
        Order.id == order_id
    )

    if lock:
        query = query.with_for_update()

    order = query.first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if user.role == "admin":
        return order

    if (
        user.role == "customer"
        and order.customer_id == user.id
    ):
        return order

    if user.role == "partner":

        assignment = (
            db.query(Assignment)
            .join(
                DeliveryPartner,
                DeliveryPartner.id == Assignment.partner_id
            )
            .filter(
                Assignment.order_id == order.id,
                DeliveryPartner.user_id == user.id
            )
            .first()
        )

        if assignment:
            return order

    raise HTTPException(
        status_code=403,
        detail="Access denied"
    )


def get_order_details(
    order_id: int,
    user: User,
    db: Session
):

    order = get_order_by_id(
        order_id,
        user,
        db
    )

    items = db.query(OrderItem).filter(
        OrderItem.order_id == order.id
    ).all()

    return OrderDetailResponse(
        **OrderResponse.model_validate(order).model_dump(),
        items=items
    )


def change_order_status(
    order_id: int,
    new_status: str,
    user: User,
    db: Session
):

    order = get_order_by_id(
        order_id,
        user,
        db,
        lock=True
    )

    old_status = order.status

    if new_status == "confirmed":

        if user.role != "admin":
            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )

        allowed_statuses = ["pending"]

    elif new_status == "cancelled":

        if user.role not in ["customer", "admin"]:
            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )

        allowed_statuses = [
            "pending",
            "confirmed"
        ]

    else:

        raise HTTPException(
            status_code=400,
            detail="Invalid status transition"
        )

    if old_status not in allowed_statuses:

        raise HTTPException(
            status_code=409,
            detail="Order status cannot be changed"
        )

    try:

        order.status = new_status

        add_status_history(
            db,
            order.id,
            old_status,
            new_status,
            user.id
        )

        db.add(Notification(
            user_id=order.customer_id,
            title="Order Status Updated",
            message=(
                f"Order #{order.id} is now "
                f"{new_status}."
            )
        ))

        db.commit()
        db.refresh(order)

        return order

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to update order"
        )


def get_order_history(
    order_id: int,
    user: User,
    db: Session
):

    order = get_order_by_id(
        order_id,
        user,
        db
    )

    return (
        db.query(StatusHistory)
        .filter(
            StatusHistory.order_id == order.id
        )
        .order_by(StatusHistory.id.asc())
        .all()
    )
