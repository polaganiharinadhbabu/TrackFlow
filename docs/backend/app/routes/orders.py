
from fastapi import (
    APIRouter,
    Depends,
    Query
)

from sqlalchemy.orm import Session

from app.database.postgres import get_db

from app.models.user import User

from app.core.dependencies import (
    get_current_user,
    require_role
)

from app.schemas.order import (
    OrderCreate,
    OrderResponse,
    OrderDetailResponse,
    StatusHistoryResponse
)

from app.services.order_service import (
    create_order,
    get_orders,
    get_order_details,
    change_order_status,
    get_order_history
)


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)


@router.post(
    "/",
    response_model=OrderResponse,
    status_code=201
)
def add_order(
    data: OrderCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role("customer"))
):

    return create_order(data, user, db)


@router.get(
    "/",
    response_model=list[OrderResponse]
)
def list_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return get_orders(
        user,
        db,
        skip,
        limit
    )


@router.get(
    "/{order_id}",
    response_model=OrderDetailResponse
)
def order_details(
    order_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return get_order_details(
        order_id,
        user,
        db
    )


@router.patch(
    "/{order_id}/confirm",
    response_model=OrderResponse
)
def confirm_order(
    order_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):

    return change_order_status(
        order_id,
        "confirmed",
        admin,
        db
    )


@router.patch(
    "/{order_id}/cancel",
    response_model=OrderResponse
)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(
        require_role("customer", "admin")
    )
):

    return change_order_status(
        order_id,
        "cancelled",
        user,
        db
    )


@router.get(
    "/{order_id}/history",
    response_model=list[StatusHistoryResponse]
)
def order_history(
    order_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return get_order_history(
        order_id,
        user,
        db
    )
