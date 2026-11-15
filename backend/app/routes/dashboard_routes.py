from flask import Blueprint
from app.extensions import db
from app.models.user import User
from app.models.donor import Donor
from app.models.blood_request import BloodRequest
from app.models.donor_response import DonorResponse
from app.models.donation import Donation
from app.utils.responses import api_response, api_error
from app.utils.decorators import role_required, donor_required, requester_required, admin_required
from app.services.matching_service import get_compatible_donor_groups, COMPATIBLE_DONORS_FOR_RECIPIENT, CAN_DONATE_TO_RECIPIENTS
from app.services.report_service import get_admin_dashboard_metrics, get_charts_data

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')

@dashboard_bp.route('/landing-stats', methods=['GET'])
def get_landing_stats():
    """Returns dynamic landing page statistics and compatibility matrix."""
    verified_donors = Donor.query.filter_by(verification_status='Verified').count()
    total_requests = BloodRequest.query.count()
    completed_donations = Donation.query.count()
    total_units = db.session.query(db.func.coalesce(db.func.sum(Donation.units_donated), 0)).scalar()

    # Blood group counts for quick preview
    bg_counts = db.session.query(
        Donor.blood_group, db.func.count(Donor.id)
    ).filter_by(verification_status='Verified').group_by(Donor.blood_group).all()
    bg_stat = {bg: count for bg, count in bg_counts}

    return api_response(data={
        'stats': {
            'registered_donors': verified_donors,
            'total_requests': total_requests,
            'successful_donations': completed_donations,
            'units_saved': int(total_units) if total_units else 0,
        },
        'blood_group_counts': bg_stat,
        'compatibility': {
            'can_receive_from': COMPATIBLE_DONORS_FOR_RECIPIENT,
            'can_donate_to': CAN_DONATE_TO_RECIPIENTS,
        }
    })

@dashboard_bp.route('/donor', methods=['GET'])
@donor_required
def get_donor_dashboard(current_user):
    """
    Returns data for Donor Dashboard cards:
    - My Blood Group
    - Availability Status
    - Verification Status
    - Matching Requests
    - Accepted Requests
    - Completed Donations
    """
    donor = current_user.donor_profile
    if not donor:
        return api_error("Donor profile not found.", status_code=404)

    # 1. Matching active requests
    active_requests = BloodRequest.query.filter(
        BloodRequest.status.in_(['Pending', 'In Progress', 'Accepted'])
    ).all()
    matching_req_count = 0
    recent_matching = []
    for req in active_requests:
        compatible = get_compatible_donor_groups(req.blood_group)
        if donor.blood_group in compatible:
            matching_req_count += 1
            if len(recent_matching) < 5:
                # Check if responded
                resp = DonorResponse.query.filter_by(request_id=req.id, donor_id=donor.id).first()
                r_dict = req.to_dict(include_private=True)
                r_dict['my_response'] = resp.response_status if resp else None
                recent_matching.append(r_dict)

    # 2. Accepted responses
    accepted_count = DonorResponse.query.filter_by(
        donor_id=donor.id,
        response_status='Accepted'
    ).count()

    # 3. Completed donations
    completed_donations = Donation.query.filter_by(donor_id=donor.id).count()

    return api_response(data={
        'cards': {
            'blood_group': donor.blood_group,
            'availability_status': donor.availability_status,
            'verification_status': donor.verification_status,
            'matching_requests_count': matching_req_count,
            'accepted_requests_count': accepted_count,
            'completed_donations_count': completed_donations,
        },
        'profile': donor.to_dict(include_sensitive=True),
        'recent_matching_requests': recent_matching,
    })

@dashboard_bp.route('/requester', methods=['GET'])
@requester_required
def get_requester_dashboard(current_user):
    """
    Returns data for Requester Dashboard cards:
    - Total Requests
    - Pending Requests
    - Accepted Responses
    - Completed Requests
    """
    user_requests = BloodRequest.query.filter_by(requester_id=current_user.id).all()
    request_ids = [r.id for r in user_requests]

    total_requests = len(user_requests)
    pending_requests = sum(1 for r in user_requests if r.status == 'Pending')
    completed_requests = sum(1 for r in user_requests if r.status == 'Completed')

    accepted_responses = 0
    if request_ids:
        accepted_responses = DonorResponse.query.filter(
            DonorResponse.request_id.in_(request_ids),
            DonorResponse.response_status == 'Accepted'
        ).count()

    # Recent 5 requests with responses count
    recent_requests = []
    for r in sorted(user_requests, key=lambda x: x.created_at, reverse=True)[:5]:
        r_dict = r.to_dict(include_private=True)
        r_dict['responses_count'] = DonorResponse.query.filter_by(request_id=r.id).count()
        recent_requests.append(r_dict)

    return api_response(data={
        'cards': {
            'total_requests': total_requests,
            'pending_requests': pending_requests,
            'accepted_responses': accepted_responses,
            'completed_requests': completed_requests,
        },
        'recent_requests': recent_requests,
    })

@dashboard_bp.route('/admin', methods=['GET'])
@admin_required
def get_admin_dashboard(current_user):
    """Admin dashboard stats and metrics."""
    metrics = get_admin_dashboard_metrics()
    charts = get_charts_data()
    return api_response(data={
        'metrics': metrics,
        'charts': charts
    })
