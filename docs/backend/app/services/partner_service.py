
from fastapi import HTTPException

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.models.delivery_partner import DeliveryPartner

from app.schemas.partner import PartnerCreate

from app.core.security import hash_password


def create_partner(data: PartnerCreate, db: Session):

    email = data.email.lower()

    existing = db.query(User).filter(
        User.email == email
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    try:

        user = User(
            name=data.name,
            email=email,
            password_hash=hash_password(data.password),
            phone=data.phone,
            role="partner",
            is_active=True
        )

        db.add(user)

        db.flush()

        partner = DeliveryPartner(
            user_id=user.id,
            vehicle_type=data.vehicle_type,
            vehicle_number=data.vehicle_number.upper(),
            is_available=True
        )

        db.add(partner)

        db.commit()

        db.refresh(partner)

        return partner

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Unable to create delivery partner"
        )


def get_all_partners(db: Session):

    return db.query(DeliveryPartner).all()


def get_available_partners(db: Session):

    return (
        db.query(DeliveryPartner)
        .join(User, DeliveryPartner.user_id == User.id)
        .filter(
            DeliveryPartner.is_available.is_(True),
            User.is_active.is_(True)
        )
        .all()
    )
