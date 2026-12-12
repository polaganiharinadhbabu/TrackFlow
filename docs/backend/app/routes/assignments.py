
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.postgres import get_db
from app.models.user import User

from app.core.dependencies import (
    get_current_user,
    require_role
)

from app.schemas.assignment import (
    AssignmentCreate,
    AssignmentResponse,
    DeliveryStatusUpdate
)

from app.services.assignment_service import (
    assign_delivery,
    get_assignments,
    get_assignment,
    update_delivery_status
)


router = APIRouter(
    prefix="/api/assignments",
    tags=["Delivery Assignments"]
)


@router.post(
    "/",
    response_model=AssignmentResponse,
    status_code=201
)
def create_assignment(
    data: AssignmentCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin"))
):

    return assign_delivery(data, admin, db)


@router.get(
    "/",
    response_model=list[AssignmentResponse]
)
def list_assignments(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return get_assignments(user, db)


@router.get(
    "/{assignment_id}",
    response_model=AssignmentResponse
)
def assignment_details(
    assignment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return get_assignment(
        assignment_id,
        user,
        db
    )


@router.patch(
    "/{assignment_id}/status",
    response_model=AssignmentResponse
)
def change_delivery_status(
    assignment_id: int,
    data: DeliveryStatusUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role("partner"))
):

    return update_delivery_status(
        assignment_id,
        data.status,
        user,
        db
    )
