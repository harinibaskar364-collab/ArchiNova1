from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.models import Notification
from backend.app.schemas.schemas import NotificationResponse

router = APIRouter(prefix="/notifications", tags=["Smart Alerts & Notifications"])


@router.get("", response_model=List[NotificationResponse])
def get_notifications(db: Session = Depends(get_db)):
    """Fetch user's smart alerts and system notifications."""
    notifs = db.query(Notification).order_by(Notification.created_at.desc()).all()
    if not notifs:
        # Seed default helpful alerts if empty
        defaults = [
            Notification(
                user_id=1,
                title="Professional Verification Reminder",
                message="Always verify structural steel rebar bend dimensions and cement batch test certificates with your structural consultant.",
                alert_type="verification"
            ),
            Notification(
                user_id=1,
                title="Monsoon Waterproofing Advisory",
                message="Seasonal rainfall advisory: check slab corners and expansion joints for early sealing before foundation backfilling.",
                alert_type="info"
            )
        ]
        db.add_all(defaults)
        db.commit()
        notifs = db.query(Notification).order_by(Notification.created_at.desc()).all()

    return notifs


@router.put("/{id}/read", response_model=NotificationResponse)
def mark_notification_read(id: int, db: Session = Depends(get_db)):
    """Mark a notification as read."""
    notif = db.query(Notification).filter(Notification.id == id).first()
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found.")
    notif.is_read = True
    db.commit()
    db.refresh(notif)
    return notif


@router.put("/mark-all-read")
def mark_all_read(db: Session = Depends(get_db)):
    """Mark all notifications as read."""
    db.query(Notification).filter(Notification.is_read == False).update({"is_read": True})
    db.commit()
    return {"message": "All notifications marked as read."}
