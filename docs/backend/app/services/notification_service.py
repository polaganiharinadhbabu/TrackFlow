
from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.models.notification import Notification


# Get all notifications
def get_notifications(
    user_id: int,
    db: Session,
    skip: int = 0,
    limit: int = 50
):

    return db.query(Notification).filter(
        Notification.user_id == user_id
    ).order_by(
        Notification.created_at.desc(),
        Notification.id.desc()
    ).offset(skip).limit(limit).all()


# Get unread notification count
def get_unread_count(
    user_id: int,
    db: Session
):

    count = db.query(Notification).filter(
        Notification.user_id == user_id,
        Notification.is_read == False
    ).count()

    return {
        "unread_count": count
    }


# Mark single notification as read
def mark_as_read(
    notification_id: int,
    user_id: int,
    db: Session
):

    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == user_id
    ).first()

    if not notification:

        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    notification.is_read = True

    db.commit()

    db.refresh(notification)

    return notification


# Mark all notifications as read
def mark_all_as_read(
    user_id: int,
    db: Session
):

    db.query(Notification).filter(
        Notification.user_id == user_id,
        Notification.is_read == False
    ).update(
        {"is_read": True},
        synchronize_session=False
    )

    db.commit()

    return {
        "message": "All notifications marked as read"
    }


# Delete notification
def delete_notification(
    notification_id: int,
    user_id: int,
    db: Session
):

    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == user_id
    ).first()

    if not notification:

        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    db.delete(notification)

    db.commit()

    return {
        "message": "Notification deleted successfully"
    }
