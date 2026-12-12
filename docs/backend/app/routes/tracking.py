
from fastapi import APIRouter, Depends, Query

from sqlalchemy.orm import Session

from app.database.postgres import get_db

from app.models.user import User

from app.core.dependencies import (
    get_current_user,
    require_role
)

from app.schemas.tracking import (
    LocationUpdate,
    LocationResponse
)

from app.services.tracking_service import (
    update_location,
    get_latest_location,
    get_tracking_history
)


router = APIRouter(
    prefix="/api/tracking",
    tags=["Live Tracking"]
)


@router.post(
    "/location",
    response_model=LocationResponse,
    status_code=201
)
def add_location(
    data: LocationUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role("partner"))
):

    return update_location(
        data,
        user,
        db
    )


@router.get(
    "/{order_id}/latest",
    response_model=LocationResponse
)
def latest_location(
    order_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return get_latest_location(
        order_id,
        user,
        db
    )


@router.get(
    "/{order_id}/history",
    response_model=list[LocationResponse]
)
def tracking_history(
    order_id: int,
    limit: int = Query(
        default=100,
        ge=1,
        le=500
    ),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return get_tracking_history(
        order_id,
        user,
        db,
        limit
    )
