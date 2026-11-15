from flask import Blueprint, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.extensions import db, limiter
from app.models.user import User
from app.models.donor import Donor
from app.models.admin import Admin
from app.utils.responses import api_response, api_error
from app.utils.validators import (
    validate_email_format,
    validate_password_strength,
    validate_blood_group,
    validate_phone,
    validate_age,
)
from app.utils.decorators import authenticated_user
from app.utils.helpers import log_activity
from app.services.notification_service import create_notification

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register', methods=['POST'])
@limiter.limit("20 per minute")
def register():
    """
    Registers a new user account.
    Supports role='donor' (with extended medical/location fields) or role='requester'.
    """
    data = request.get_json() or {}

    role = data.get('role', '').strip().lower()
    if role not in ['donor', 'requester']:
        return api_error("Invalid registration role. Must be 'donor' or 'requester'.", status_code=400)

    # Validate standard user fields
    full_name = data.get('full_name', '').strip()
    if not full_name or len(full_name) < 2:
        return api_error("Full name is required (minimum 2 characters).", status_code=400)

    email = data.get('email', '').strip()
    is_valid_email, email_res = validate_email_format(email)
    if not is_valid_email:
        return api_error(email_res, status_code=400)
    email = email_res

    # Check email uniqueness
    if User.query.filter_by(email=email).first():
        return api_error("An account with this email address already exists.", status_code=409)

    phone = data.get('phone', '').strip()
    is_valid_phone, phone_res = validate_phone(phone)
    if not is_valid_phone:
        return api_error(phone_res, status_code=400)

    city = data.get('city', '').strip()
    if not city:
        return api_error("City is required.", status_code=400)

    password = data.get('password', '')
    is_valid_pass, pass_res = validate_password_strength(password)
    if not is_valid_pass:
        return api_error(pass_res, status_code=400)

    try:
        # Create base User
        new_user = User(
            full_name=full_name,
            email=email,
            phone=phone,
            role=role,
            city=city,
            is_active=True
        )
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.flush()  # obtain new_user.id

        # If donor, validate and create Donor profile
        if role == 'donor':
            age = data.get('age')
            is_valid_age, age_res = validate_age(age)
            if not is_valid_age:
                db.session.rollback()
                return api_error(age_res, status_code=400)

            blood_group = data.get('blood_group', '').strip()
            is_valid_bg, bg_res = validate_blood_group(blood_group)
            if not is_valid_bg:
                db.session.rollback()
                return api_error(bg_res, status_code=400)

            area = data.get('area', '').strip()
            if not area:
                db.session.rollback()
                return api_error("Area/Neighborhood is required for donors.", status_code=400)

            gender = data.get('gender', '').strip() or None
            contact_consent = bool(data.get('contact_consent', True))

            donor_profile = Donor(
                user_id=new_user.id,
                age=age_res,
                blood_group=bg_res,
                gender=gender,
                area=area,
                availability_status=True,
                contact_consent=contact_consent,
                verification_status='Pending'
            )
            db.session.add(donor_profile)

            # Send welcome notification to donor
            create_notification(
                user_id=new_user.id,
                title="Welcome to CrimsonFlow!",
                message="Thank you for signing up to save lives. Your donor profile is under admin review. Once verified, you will appear in searches and be matched with urgent requests.",
                notification_type='verification'
            )
        else:
            # Send welcome notification to requester
            create_notification(
                user_id=new_user.id,
                title="Welcome to CrimsonFlow",
                message="You can now search for verified blood donors and submit emergency blood requests anytime.",
                notification_type='system'
            )

        db.session.commit()

        # Audit log
        log_activity(new_user.id, "USER_REGISTERED", f"New {role} registered: {email}")

        # Generate JWT access token for automatic login
        access_token = create_access_token(identity=str(new_user.id))

        return api_response(
            data={
                'user': new_user.to_dict(),
                'access_token': access_token,
            },
            message=f"Registration successful! Welcome to CrimsonFlow.",
            status_code=201
        )
    except Exception as e:
        db.session.rollback()
        return api_error(f"Registration failed: {str(e)}", status_code=500)

@auth_bp.route('/login', methods=['POST'])
@limiter.limit("30 per minute")
def login():
    """Authenticates user with email and password, returning JWT access token."""
    data = request.get_json() or {}

    email = data.get('email', '').strip()
    password = data.get('password', '')

    if not email or not password:
        return api_error("Email and password are required.", status_code=400)

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return api_error("Invalid email address or password.", status_code=401)

    if not user.is_active:
        return api_error("Your account has been deactivated or suspended. Please contact administrator.", status_code=403)

    access_token = create_access_token(identity=str(user.id))
    log_activity(user.id, "USER_LOGIN", f"User {user.email} logged in successfully.")

    return api_response(
        data={
            'user': user.to_dict(),
            'access_token': access_token,
        },
        message=f"Welcome back, {user.full_name}!",
        status_code=200
    )

@auth_bp.route('/logout', methods=['POST'])
@authenticated_user
def logout(current_user):
    """Logs out the current user session."""
    log_activity(current_user.id, "USER_LOGOUT", f"User {current_user.email} logged out.")
    return api_response(message="Logged out successfully.")

@auth_bp.route('/profile', methods=['GET'])
@authenticated_user
def get_profile(current_user):
    """Retrieves current authenticated user's profile details."""
    data = current_user.to_dict()
    if current_user.role == 'donor' and current_user.donor_profile:
        data['donor'] = current_user.donor_profile.to_dict(include_sensitive=True)
    elif current_user.role == 'admin' and current_user.admin_profile:
        data['admin'] = current_user.admin_profile.to_dict()
    return api_response(data=data)

@auth_bp.route('/change-password', methods=['PUT'])
@authenticated_user
def change_password(current_user):
    """Changes current user's password after validating current password."""
    data = request.get_json() or {}
    current_password = data.get('current_password', '')
    new_password = data.get('new_password', '')

    if not current_user.check_password(current_password):
        return api_error("Current password is incorrect.", status_code=400)

    is_valid, pass_err = validate_password_strength(new_password)
    if not is_valid:
        return api_error(pass_err, status_code=400)

    current_user.set_password(new_password)
    db.session.commit()

    log_activity(current_user.id, "PASSWORD_CHANGED", f"User {current_user.email} changed password.")
    return api_response(message="Password changed successfully.")
