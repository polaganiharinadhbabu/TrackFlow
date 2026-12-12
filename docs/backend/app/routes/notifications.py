
from fastapi import APIRouter, Depends, Query

from sqlalchemy.orm import Session

from app.database.postgres import get_db

from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.notification import (
    NotificationResponse,
    UnreadCountResponse,
    NotificationMessageResponse
)

from app.services.notification_service import (
    get_notifications,
    get_unread_count,
    mark_as_read,
    mark_all_as_read,
    delete_notification
)


router = APIRouter(
    prefix="/api/notifications",
    tags=["Notifications"]
)


# Get all notifications
@router.get(
    "/",
    response_model=list[NotificationResponse]
)
def notifications(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return get_notifications(
        user.id,
        db,
        skip,
        limit
    )


# Get unread count
@router.get(
    "/unread-count",
    response_model=UnreadCountResponse
)
def unread_count(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return get_unread_count(
        user.id,
        db
    )


# Mark all notifications as read
@router.patch(
    "/read-all",
    response_model=NotificationMessageResponse
)
def read_all_notifications(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return mark_all_as_read(
        user.id,
        db
    )


# Mark single notification as read
@router.patch(
    "/{notification_id}/read",
    response_model=NotificationResponse
)
def read_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return mark_as_read(
        notification_id,
        user.id,
        db
    )


# Delete notification
@router.delete(
    "/{notification_id}",
    response_model=NotificationMessageResponse
)
def remove_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return delete_notification(
        notification_id,
        user.id,
        db
    )
