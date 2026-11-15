from app.extensions import db
from app.models.notification import Notification

def create_notification(user_id, title, message, notification_type='system'):
    """Helper to dispatch a persistent notification to a user."""
    try:
        notif = Notification(
            user_id=user_id,
            title=title,
            message=message,
            notification_type=notification_type,
            is_read=False
        )
        db.session.add(notif)
        db.session.commit()
        return notif
    except Exception as e:
        db.session.rollback()
        print(f"[NotificationService Error] Failed to create notification: {e}")
        return None

def mark_as_read(notification_id, user_id):
    """Marks a single notification as read if owned by the user."""
    notif = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
    if notif:
        notif.is_read = True
        db.session.commit()
        return True
    return False

def mark_all_as_read(user_id):
    """Marks all unread notifications for a user as read."""
    updated = Notification.query.filter_by(user_id=user_id, is_read=False).update({'is_read': True})
    db.session.commit()
    return updated
