from app.extensions import db
from app.models.activity_log import ActivityLog

def log_activity(user_id, action, description):
    """Logs an administrative or important operational event to the activity_logs table."""
    try:
        log = ActivityLog(
            user_id=user_id,
            action=action[:100],
            description=description
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        # Logging failure should not break the parent operation
        print(f"[ActivityLog Error] Failed to record log: {e}")

def paginate_query(query, page=1, per_page=10):
    """Helper to paginate SQLAlchemy queries and return standardized metadata."""
    try:
        page = max(1, int(page))
        per_page = min(100, max(1, int(per_page)))
    except (ValueError, TypeError):
        page = 1
        per_page = 10

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return {
        'items': pagination.items,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'total': pagination.total,
        'pages': pagination.pages,
        'has_next': pagination.has_next,
        'has_prev': pagination.has_prev,
    }
