
from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from app.database.postgres import get_db

from app.core.dependencies import require_role

from app.models.user import User
from app.models.order import Order
from app.models.delivery_partner import DeliveryPartner

from app.schemas.user import UserResponse


router = APIRouter(
    prefix="/api/admin",
    tags=["Admin"]
)


@router.get(
    "/users",
    response_model=list[UserResponse]
)
def all_users(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):

    return db.query(User).all()


@router.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):

    return {
        "total_users": db.query(User).count(),

        "total_customers": db.query(User).filter(
            User.role == "customer"
        ).count(),

        "total_partners": db.query(
            DeliveryPartner
        ).count(),

        "available_partners": db.query(
            DeliveryPartner
        ).join(
            User,
            DeliveryPartner.user_id == User.id
        ).filter(
            DeliveryPartner.is_available.is_(True),
            User.is_active.is_(True)
        ).count(),

        "total_orders": db.query(Order).count(),

        "pending_orders": db.query(Order).filter(
            Order.status == "pending"
        ).count(),

        "active_deliveries": db.query(Order).filter(
            Order.status.in_([
                "assigned",
                "picked_up",
                "out_for_delivery"
            ])
        ).count(),

        "completed_orders": db.query(Order).filter(
            Order.status == "delivered"
        ).count(),

        "cancelled_orders": db.query(Order).filter(
            Order.status == "cancelled"
        ).count()
    }
