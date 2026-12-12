
from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.database.postgres import get_db

from app.models.user import User
from app.models.delivery_partner import DeliveryPartner
from app.models.assignment import Assignment
from app.models.order import Order

from app.core.dependencies import require_role

from app.schemas.partner import (
    PartnerCreate,
    PartnerResponse,
    AvailabilityUpdate
)

from app.services.partner_service import (
    create_partner,
    get_all_partners,
    get_available_partners
)


router = APIRouter(
    prefix="/api/partners",
    tags=["Delivery Partners"]
)


@router.post(
    "/",
    response_model=PartnerResponse,
    status_code=201
)
def add_partner(
    data: PartnerCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):

    return create_partner(data, db)


@router.get(
    "/",
    response_model=list[PartnerResponse]
)
def list_partners(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):

    return get_all_partners(db)


@router.get(
    "/available",
    response_model=list[PartnerResponse]
)
def available_partners(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):

    return get_available_partners(db)


@router.get(
    "/me",
    response_model=PartnerResponse
)
def partner_profile(
    db: Session = Depends(get_db),
    user: User = Depends(require_role("partner"))
):

    partner = db.query(DeliveryPartner).filter(
        DeliveryPartner.user_id == user.id
    ).first()

    if not partner:
        raise HTTPException(
            status_code=404,
            detail="Partner profile not found"
        )

    return partner


@router.patch(
    "/availability",
    response_model=PartnerResponse
)
def update_availability(
    data: AvailabilityUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role("partner"))
):

    partner = db.query(DeliveryPartner).filter(
        DeliveryPartner.user_id == user.id
    ).with_for_update().first()

    if not partner:
        raise HTTPException(
            status_code=404,
            detail="Partner profile not found"
        )

    active_assignment = (
        db.query(Assignment)
        .join(Order, Assignment.order_id == Order.id)
        .filter(
            Assignment.partner_id == partner.id,
            Order.status.in_([
                "assigned",
                "picked_up",
                "out_for_delivery"
            ])
        )
        .first()
    )

    if active_assignment and data.is_available:
        raise HTTPException(
            status_code=409,
            detail="Active delivery must be completed first"
        )

    partner.is_available = data.is_available

    db.commit()
    db.refresh(partner)

    return partner
