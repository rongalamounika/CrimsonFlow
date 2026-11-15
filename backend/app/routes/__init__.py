from app.routes.auth_routes import auth_bp
from app.routes.donor_routes import donor_bp
from app.routes.request_routes import request_bp
from app.routes.response_routes import response_bp
from app.routes.admin_routes import admin_bp
from app.routes.notification_routes import notification_bp
from app.routes.dashboard_routes import dashboard_bp

__all__ = [
    'auth_bp',
    'donor_bp',
    'request_bp',
    'response_bp',
    'admin_bp',
    'notification_bp',
    'dashboard_bp',
]
