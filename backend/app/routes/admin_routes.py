from datetime import datetime
from flask import Blueprint, request
from app.extensions import db
from app.models.user import User
from app.models.donor import Donor
from app.models.blood_request import BloodRequest
from app.models.donation import Donation
from app.models.donor_response import DonorResponse
from app.models.activity_log import ActivityLog
from app.utils.responses import api_response, api_error
from app.utils.decorators import admin_required
from app.utils.helpers import log_activity, paginate_query
from app.services.report_service import get_admin_dashboard_metrics, get_charts_data
from app.services.notification_service import create_notification

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def get_dashboard_data(current_user):
    """
    Returns high-level KPI cards and Chart.js datasets for the Admin Dashboard.
    All data queried from MySQL through backend models.
    """
    metrics = get_admin_dashboard_metrics()
    charts = get_charts_data()

    # Recent pending verifications
    pending_donors = Donor.query.filter_by(
        verification_status='Pending'
    ).order_by(Donor.created_at.desc()).limit(5).all()

    # Recent activity logs
    recent_logs = ActivityLog.query.order_by(
        ActivityLog.created_at.desc()
    ).limit(8).all()

    return api_response(data={
        'metrics': metrics,
        'charts': charts,
        'recent_pending_donors': [d.to_dict(include_sensitive=True) for d in pending_donors],
        'recent_activity_logs': [l.to_dict() for l in recent_logs]
    })

@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_all_users(current_user):
    """Lists all registered users with role filter, search, and pagination."""
    role = request.args.get('role', '').strip().lower()
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip().lower()  # 'active', 'inactive'
    page = request.args.get('page', 1)
    per_page = request.args.get('per_page', 15)

    query = User.query

    if role in ['donor', 'requester', 'admin']:
        query = query.filter_by(role=role)
    if status == 'active':
        query = query.filter_by(is_active=True)
    elif status == 'inactive':
        query = query.filter_by(is_active=False)

    if search:
        query = query.filter(
            db.or_(
                User.full_name.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%"),
                User.phone.ilike(f"%{search}%"),
                User.city.ilike(f"%{search}%")
            )
        )

    query = query.order_by(User.created_at.desc())
    pagination = paginate_query(query, page=page, per_page=per_page)

    return api_response(data={
        'users': [u.to_dict() for u in pagination['items']],
        'pagination': {
            'page': pagination['page'],
            'per_page': pagination['per_page'],
            'total': pagination['total'],
            'pages': pagination['pages'],
            'has_next': pagination['has_next'],
            'has_prev': pagination['has_prev'],
        }
    })

@admin_bp.route('/users/<int:user_id>/status', methods=['PUT'])
@admin_required
def toggle_user_status(current_user, user_id):
    """Suspends or activates a user account."""
    if user_id == current_user.id:
        return api_error("You cannot suspend your own admin account.", status_code=400)

    user = User.query.get(user_id)
    if not user:
        return api_error("User not found.", status_code=404)

    data = request.get_json() or {}
    if 'is_active' in data:
        user.is_active = bool(data['is_active'])
    else:
        user.is_active = not user.is_active

    db.session.commit()

    action_label = "Activated" if user.is_active else "Suspended"
    log_activity(
        current_user.id,
        "USER_STATUS_CHANGE",
        f"Admin {current_user.email} changed user {user.email} status to {action_label}."
    )

    create_notification(
        user_id=user.id,
        title=f"Account Status Update",
        message=f"Your CrimsonFlow account has been {action_label.lower()} by the administration.",
        notification_type='system'
    )

    return api_response(
        data=user.to_dict(),
        message=f"User account has been {action_label.lower()} successfully."
    )

@admin_bp.route('/donors', methods=['GET'])
@admin_required
def get_donors(current_user):
    """Retrieves all donors with verification status and filters."""
    status = request.args.get('verification_status', '').strip()
    blood_group = request.args.get('blood_group', '').strip().upper()
    city = request.args.get('city', '').strip()
    page = request.args.get('page', 1)
    per_page = request.args.get('per_page', 15)

    query = Donor.query.join(User, Donor.user_id == User.id)

    if status:
        query = query.filter(Donor.verification_status == status)
    if blood_group:
        query = query.filter(Donor.blood_group == blood_group)
    if city:
        query = query.filter(User.city.ilike(f"%{city}%"))

    query = query.order_by(Donor.created_at.desc())
    pagination = paginate_query(query, page=page, per_page=per_page)

    return api_response(data={
        'donors': [d.to_dict(include_sensitive=True) for d in pagination['items']],
        'pagination': {
            'page': pagination['page'],
            'per_page': pagination['per_page'],
            'total': pagination['total'],
            'pages': pagination['pages'],
            'has_next': pagination['has_next'],
            'has_prev': pagination['has_prev'],
        }
    })

@admin_bp.route('/donors/<int:donor_id>/verify', methods=['PUT'])
@admin_required
def verify_donor(current_user, donor_id):
    """
    Verifies or rejects a donor application.
    Expected JSON: { "status": "Verified" | "Rejected" }
    """
    donor = Donor.query.get(donor_id)
    if not donor:
        return api_error("Donor record not found.", status_code=404)

    data = request.get_json() or {}
    status = data.get('status', '').strip().capitalize()

    if status not in ['Verified', 'Rejected', 'Pending']:
        return api_error("Status must be 'Verified', 'Rejected', or 'Pending'.", status_code=400)

    donor.verification_status = status
    if status == 'Verified':
        donor.verified_at = datetime.utcnow()
    else:
        donor.verified_at = None

    db.session.commit()

    # Send notification to donor
    if status == 'Verified':
        notif_msg = "Congratulations! Your CrimsonFlow donor profile has been verified. You will now appear in donor searches and receive emergency match notifications."
    else:
        notif_msg = "Your donor profile verification was reviewed and set to " + status.lower() + ". Please check your information or contact support."

    create_notification(
        user_id=donor.user_id,
        title=f"Donor Verification: {status}",
        message=notif_msg,
        notification_type='verification'
    )

    log_activity(
        current_user.id,
        "DONOR_VERIFICATION",
        f"Admin {current_user.email} set donor #{donor.id} verification to {status}."
    )

    return api_response(
        data=donor.to_dict(include_sensitive=True),
        message=f"Donor verification updated to {status}."
    )

@admin_bp.route('/requests', methods=['GET'])
@admin_required
def get_all_requests(current_user):
    """Admin view of all blood requests with full patient and responder details."""
    status = request.args.get('status', '').strip()
    blood_group = request.args.get('blood_group', '').strip().upper()
    emergency_level = request.args.get('emergency_level', '').strip()
    page = request.args.get('page', 1)
    per_page = request.args.get('per_page', 15)

    query = BloodRequest.query

    if status:
        query = query.filter_by(status=status)
    if blood_group:
        query = query.filter_by(blood_group=blood_group)
    if emergency_level:
        query = query.filter_by(emergency_level=emergency_level)

    query = query.order_by(BloodRequest.created_at.desc())
    pagination = paginate_query(query, page=page, per_page=per_page)

    results = []
    for req in pagination['items']:
        req_dict = req.to_dict(include_private=True)
        # Include responses
        responses = DonorResponse.query.filter_by(request_id=req.id).all()
        req_dict['responses'] = [r.to_dict() for r in responses]
        results.append(req_dict)

    return api_response(data={
        'requests': results,
        'pagination': {
            'page': pagination['page'],
            'per_page': pagination['per_page'],
            'total': pagination['total'],
            'pages': pagination['pages'],
            'has_next': pagination['has_next'],
            'has_prev': pagination['has_prev'],
        }
    })

@admin_bp.route('/donations', methods=['GET'])
@admin_required
def get_donations(current_user):
    """Admin view of all completed donation records."""
    page = request.args.get('page', 1)
    per_page = request.args.get('per_page', 15)

    query = Donation.query.order_by(Donation.donation_date.desc(), Donation.created_at.desc())
    pagination = paginate_query(query, page=page, per_page=per_page)

    return api_response(data={
        'donations': [d.to_dict() for d in pagination['items']],
        'pagination': {
            'page': pagination['page'],
            'per_page': pagination['per_page'],
            'total': pagination['total'],
            'pages': pagination['pages'],
            'has_next': pagination['has_next'],
            'has_prev': pagination['has_prev'],
        }
    })

@admin_bp.route('/donations', methods=['POST'])
@admin_required
def record_donation(current_user):
    """
    Authorized personnel or admin confirms donation completion.
    Creates record in donations table, updates request status to 'Completed'.
    """
    data = request.get_json() or {}
    request_id = data.get('request_id')
    donor_id = data.get('donor_id')
    units_donated = int(data.get('units_donated', 1))
    donation_date_str = data.get('donation_date', '').strip()
    hospital_name = data.get('hospital_name', '').strip()

    if not request_id or not donor_id:
        return api_error("Both request_id and donor_id are required.", status_code=400)

    req = BloodRequest.query.get(request_id)
    if not req:
        return api_error("Blood request not found.", status_code=404)

    donor = Donor.query.get(donor_id)
    if not donor:
        return api_error("Donor not found.", status_code=404)

    if donation_date_str:
        try:
            donation_date = datetime.strptime(donation_date_str, '%Y-%m-%d').date()
        except ValueError:
            donation_date = datetime.utcnow().date()
    else:
        donation_date = datetime.utcnow().date()

    if not hospital_name:
        hospital_name = req.hospital_name

    new_donation = Donation(
        request_id=req.id,
        donor_id=donor.id,
        units_donated=units_donated,
        donation_date=donation_date,
        hospital_name=hospital_name,
        status='Completed',
        verified_by=current_user.id
    )
    db.session.add(new_donation)

    # Mark the request as Completed
    req.status = 'Completed'

    db.session.commit()

    # Notify requester & donor
    create_notification(
        user_id=req.requester_id,
        title="Donation Completed & Confirmed",
        message=f"Blood donation for request #{req.id} (Patient: {req.patient_name}) has been verified and marked as Completed. Thank you!",
        notification_type='status_change'
    )
    create_notification(
        user_id=donor.user_id,
        title="Donation Verified! Life Saved",
        message=f"Your blood donation at {hospital_name} on {donation_date} has been officially recorded and verified. You made a life-saving difference!",
        notification_type='status_change'
    )

    log_activity(
        current_user.id,
        "DONATION_RECORDED",
        f"Admin confirmed donation #{new_donation.id} for request #{req.id} by donor #{donor.id}."
    )

    return api_response(
        data=new_donation.to_dict(),
        message="Donation confirmed and request marked as Completed.",
        status_code=201
    )

@admin_bp.route('/reports', methods=['GET'])
@admin_required
def get_reports(current_user):
    """Detailed analytics and statistics report."""
    metrics = get_admin_dashboard_metrics()
    charts = get_charts_data()

    # Top hospitals by blood requests
    top_hospitals = db.session.query(
        BloodRequest.hospital_name, db.func.count(BloodRequest.id)
    ).group_by(BloodRequest.hospital_name).order_by(db.func.count(BloodRequest.id).desc()).limit(5).all()

    # Top cities by donor concentration
    top_cities = db.session.query(
        User.city, db.func.count(Donor.id)
    ).join(Donor, Donor.user_id == User.id).group_by(User.city).order_by(db.func.count(Donor.id).desc()).limit(5).all()

    return api_response(data={
        'summary': metrics,
        'charts': charts,
        'top_hospitals': [{'name': h[0], 'requests': h[1]} for h in top_hospitals],
        'top_cities': [{'city': c[0], 'donors': c[1]} for c in top_cities],
    })

@admin_bp.route('/activity-logs', methods=['GET'])
@admin_required
def get_activity_logs(current_user):
    """Retrieves system-wide audit activity logs with pagination."""
    action = request.args.get('action', '').strip()
    page = request.args.get('page', 1)
    per_page = request.args.get('per_page', 20)

    query = ActivityLog.query
    if action:
        query = query.filter(ActivityLog.action.ilike(f"%{action}%"))

    query = query.order_by(ActivityLog.created_at.desc())
    pagination = paginate_query(query, page=page, per_page=per_page)

    return api_response(data={
        'logs': [l.to_dict() for l in pagination['items']],
        'pagination': {
            'page': pagination['page'],
            'per_page': pagination['per_page'],
            'total': pagination['total'],
            'pages': pagination['pages'],
            'has_next': pagination['has_next'],
            'has_prev': pagination['has_prev'],
        }
    })
