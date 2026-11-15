from flask import Blueprint, request
from app.extensions import db
from app.models.notification import Notification
from app.utils.responses import api_response, api_error
from app.utils.decorators import authenticated_user
from app.services.notification_service import mark_as_read, mark_all_as_read

notification_bp = Blueprint('notifications', __name__, url_prefix='/api/notifications')

@notification_bp.route('', methods=['GET'])
@authenticated_user
def get_notifications(current_user):
    """Retrieves all notifications for current user with unread count."""
    notifications = Notification.query.filter_by(
        user_id=current_user.id
    ).order_by(Notification.created_at.desc()).limit(50).all()

    unread_count = Notification.query.filter_by(
        user_id=current_user.id,
        is_read=False
    ).count()

    return api_response(data={
        'notifications': [n.to_dict() for n in notifications],
        'unread_count': unread_count,
    })

@notification_bp.route('/<int:notification_id>/read', methods=['PUT'])
@authenticated_user
def mark_notification_read(current_user, notification_id):
    """Marks a single notification as read."""
    success = mark_as_read(notification_id, current_user.id)
    if not success:
        return api_error("Notification not found or access denied.", status_code=404)
    return api_response(message="Notification marked as read.")

@notification_bp.route('/read-all', methods=['PUT'])
@authenticated_user
def mark_all_notifications_read(current_user):
    """Marks all unread notifications for current user as read."""
    count = mark_all_as_read(current_user.id)
    return api_response(message=f"Marked {count} notifications as read.")
