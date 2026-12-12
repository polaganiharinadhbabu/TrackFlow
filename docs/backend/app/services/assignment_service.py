
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.user import User
from app.models.order import Order
from app.models.assignment import Assignment
from app.models.delivery_partner import DeliveryPartner
from app.models.notification import Notification

from app.schemas.assignment import AssignmentCreate
from app.services.order_service import add_status_history


def assign_delivery(
    data: AssignmentCreate,
    admin: User,
    db: Session
):

    order = db.query(Order).filter(
        Order.id == data.order_id
    ).with_for_update().first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status != "confirmed":
        raise HTTPException(
            status_code=409,
            detail="Only confirmed orders can be assigned"
        )

    partner = db.query(DeliveryPartner).filter(
        DeliveryPartner.id == data.partner_id
    ).with_for_update().first()

    if not partner:
        raise HTTPException(
            status_code=404,
            detail="Delivery partner not found"
        )

    partner_user = db.get(User, partner.user_id)

    if not partner_user or not partner_user.is_active:
        raise HTTPException(
            status_code=409,
            detail="Delivery partner is inactive"
        )

    if not partner.is_available:
        raise HTTPException(
            status_code=409,
            detail="Delivery partner is not available"
        )

    existing = db.query(Assignment).filter(
        Assignment.order_id == order.id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Order already assigned"
        )

    try:

        assignment = Assignment(
            order_id=order.id,
            partner_id=partner.id,
            status="assigned"
        )

        db.add(assignment)

        order.status = "assigned"

        partner.is_available = False

        add_status_history(
            db,
            order.id,
            "confirmed",
            "assigned",
            admin.id
        )

        db.add(Notification(
            user_id=order.customer_id,
            title="Delivery Partner Assigned",
            message=f"Order #{order.id} has been assigned."
        ))

        db.add(Notification(
            user_id=partner.user_id,
            title="New Delivery Assignment",
            message=f"You have been assigned order #{order.id}."
        ))

        db.commit()
        db.refresh(assignment)

        return assignment

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to assign delivery"
        )


def get_assignments(user: User, db: Session):

    query = db.query(Assignment)

    if user.role == "partner":

        query = query.join(
            DeliveryPartner,
            DeliveryPartner.id == Assignment.partner_id
        ).filter(
            DeliveryPartner.user_id == user.id
        )

    elif user.role == "customer":

        query = query.join(
            Order,
            Order.id == Assignment.order_id
        ).filter(
            Order.customer_id == user.id
        )

    elif user.role != "admin":

        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return query.order_by(
        Assignment.id.desc()
    ).all()


def get_assignment(
    assignment_id: int,
    user: User,
    db: Session
):

    assignment = db.get(Assignment, assignment_id)

    if not assignment:
        raise HTTPException(
            status_code=404,
            detail="Assignment not found"
        )

    order = db.get(Order, assignment.order_id)

    partner = db.get(
        DeliveryPartner,
        assignment.partner_id
    )

    if user.role == "admin":
        return assignment

    if (
        user.role == "customer"
        and order.customer_id == user.id
    ):
        return assignment

    if (
        user.role == "partner"
        and partner.user_id == user.id
    ):
        return assignment

    raise HTTPException(
        status_code=403,
        detail="Access denied"
    )


def update_delivery_status(
    assignment_id: int,
    new_status: str,
    user: User,
    db: Session
):

    assignment = get_assignment(
        assignment_id,
        user,
        db
    )

    if user.role != "partner":
        raise HTTPException(
            status_code=403,
            detail="Only delivery partners can update status"
        )

    order = db.query(Order).filter(
        Order.id == assignment.order_id
    ).with_for_update().first()

    partner = db.query(DeliveryPartner).filter(
        DeliveryPartner.id == assignment.partner_id
    ).with_for_update().first()

    db.refresh(assignment)

    transitions = {
        "assigned": "picked_up",
        "picked_up": "out_for_delivery",
        "out_for_delivery": "delivered"
    }

    old_status = order.status

    if transitions.get(old_status) != new_status:

        raise HTTPException(
            status_code=409,
            detail="Invalid delivery status transition"
        )

    try:

        order.status = new_status

        assignment.status = new_status

        if new_status == "delivered":

            assignment.completed_at = datetime.now(
                timezone.utc
            )

            partner.is_available = True

        add_status_history(
            db,
            order.id,
            old_status,
            new_status,
            user.id
        )

        db.add(Notification(
            user_id=order.customer_id,
            title="Delivery Status Updated",
            message=(
                f"Order #{order.id} is now "
                f"{new_status.replace('_', ' ')}."
            )
        ))

        db.commit()
        db.refresh(assignment)

        return assignment

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to update delivery status"
        )
