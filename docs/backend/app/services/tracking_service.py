
from datetime import datetime, timezone

from fastapi import HTTPException

from sqlalchemy.orm import Session

from pymongo import DESCENDING
from pymongo.errors import PyMongoError

from app.database.mongodb import tracking_collection

from app.models.user import User
from app.models.order import Order
from app.models.assignment import Assignment
from app.models.delivery_partner import DeliveryPartner

from app.schemas.tracking import LocationUpdate

from app.services.order_service import get_order_by_id


def serialize_location(document):

    return {
        "id": str(document["_id"]),
        "order_id": document["order_id"],
        "partner_id": document["partner_id"],
        "latitude": document["latitude"],
        "longitude": document["longitude"],
        "speed": document.get("speed"),
        "accuracy": document.get("accuracy"),
        "timestamp": document["timestamp"]
    }


def update_location(
    data: LocationUpdate,
    user: User,
    db: Session
):

    if user.role != "partner":

        raise HTTPException(
            status_code=403,
            detail="Only delivery partners can update location"
        )

    partner = db.query(DeliveryPartner).filter(
        DeliveryPartner.user_id == user.id
    ).first()

    if not partner:

        raise HTTPException(
            status_code=404,
            detail="Delivery partner not found"
        )

    order = db.query(Order).filter(
        Order.id == data.order_id
    ).with_for_update().first()

    if not order:

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    assignment = db.query(Assignment).filter(
        Assignment.order_id == data.order_id,
        Assignment.partner_id == partner.id
    ).first()

    if not assignment:

        raise HTTPException(
            status_code=403,
            detail="This order is not assigned to you"
        )

    if order.status not in [
        "picked_up",
        "out_for_delivery"
    ]:

        raise HTTPException(
            status_code=409,
            detail="GPS tracking is not active for this order"
        )

    document = {
        "order_id": order.id,
        "partner_id": partner.id,
        "latitude": data.latitude,
        "longitude": data.longitude,
        "speed": data.speed,
        "accuracy": data.accuracy,
        "timestamp": datetime.now(timezone.utc)
    }

    try:

        result = tracking_collection.insert_one(
            document
        )

        document["_id"] = result.inserted_id

        return serialize_location(document)

    except PyMongoError:

        raise HTTPException(
            status_code=503,
            detail="Tracking database unavailable"
        )


def get_latest_location(
    order_id: int,
    user: User,
    db: Session
):

    get_order_by_id(
        order_id,
        user,
        db
    )

    try:

        document = tracking_collection.find_one(
            {"order_id": order_id},
            sort=[
                ("timestamp", DESCENDING),
                ("_id", DESCENDING)
            ]
        )

    except PyMongoError:

        raise HTTPException(
            status_code=503,
            detail="Tracking database unavailable"
        )

    if not document:

        raise HTTPException(
            status_code=404,
            detail="No tracking location found"
        )

    return serialize_location(document)


def get_tracking_history(
    order_id: int,
    user: User,
    db: Session,
    limit: int = 100
):

    get_order_by_id(
        order_id,
        user,
        db
    )

    try:

        documents = tracking_collection.find(
            {"order_id": order_id}
        ).sort([
            ("timestamp", DESCENDING),
            ("_id", DESCENDING)
        ]).limit(limit)

        return [
            serialize_location(document)
            for document in documents
        ]

    except PyMongoError:

        raise HTTPException(
            status_code=503,
            detail="Tracking database unavailable"
        )
