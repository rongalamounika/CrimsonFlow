from functools import wraps
from flask import request
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.models.user import User
from app.utils.responses import api_error

def role_required(*allowed_roles):
    """
    Decorator to verify JWT and ensure current user holds one of the required roles
    and has an active account. Passes current_user to the decorated route function.
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
            except Exception as e:
                return api_error("Missing or invalid authentication token", status_code=401)

            identity = get_jwt_identity()
            # identity can be the user id or stringified user id
            try:
                user_id = int(identity)
            except (ValueError, TypeError):
                return api_error("Invalid token identity", status_code=401)

            user = User.query.get(user_id)
            if not user:
                return api_error("User account not found", status_code=404)

            if not user.is_active:
                return api_error("Your account has been deactivated or suspended. Please contact administrator.", status_code=403)

            if allowed_roles and user.role not in allowed_roles:
                return api_error(
                    f"Access forbidden: requires one of [{', '.join(allowed_roles)}] privileges",
                    status_code=403
                )

            return fn(current_user=user, *args, **kwargs)
        return wrapper
    return decorator

def admin_required(fn):
    """Shorthand decorator for Admin-only routes."""
    return role_required('admin')(fn)

def donor_required(fn):
    """Shorthand decorator for Donor-only routes."""
    return role_required('donor')(fn)

def requester_required(fn):
    """Shorthand decorator for Requester-only routes."""
    return role_required('requester')(fn)

def authenticated_user(fn):
    """Decorator requiring any valid authenticated user regardless of role."""
    return role_required('admin', 'donor', 'requester')(fn)
