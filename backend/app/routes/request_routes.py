from datetime import datetime
from flask import Blueprint, request
from app.extensions import db
from app.models.user import User
from app.models.donor import Donor
from app.models.blood_request import BloodRequest
from app.models.donor_response import DonorResponse
from app.models.donation import Donation
from app.utils.responses import api_response, api_error
from app.utils.decorators import role_required, requester_required, authenticated_user, admin_required
from app.utils.validators import (
    validate_blood_group,
    validate_emergency_level,
    validate_phone,
    VALID_REQUEST_STATUSES
)
from app.utils.helpers import log_activity, paginate_query
from app.services.matching_service import notify_matching_donors, find_matching_donors

request_bp = Blueprint('requests', __name__, url_prefix='/api/requests')

@request_bp.route('/public-stats', methods=['GET'])
def get_public_stats():
    """Returns general public statistics for the landing page."""
    total_donors = Donor.query.filter_by(verification_status='Verified').count()
    total_requests = BloodRequest.query.count()
    successful_donations = Donation.query.count()
    total_units_donated = db.session.query(db.func.coalesce(db.func.sum(Donation.units_donated), 0)).scalar()

    return api_response(data={
        'registered_donors': total_donors,
        'total_requests': total_requests,
        'successful_donations': successful_donations,
        'units_saved': int(total_units_donated) if total_units_donated else 0,
    })

@request_bp.route('', methods=['POST'])
@requester_required
def create_request(current_user):
    """
    Submits a new emergency blood request.
    Identifies compatible donors, triggers notifications, and logs activity.
    """
    data = request.get_json() or {}

    patient_name = data.get('patient_name', '').strip()
    if not patient_name:
        return api_error("Patient name is required.", status_code=400)

    blood_group = data.get('blood_group', '').strip()
    is_valid_bg, bg_res = validate_blood_group(blood_group)
    if not is_valid_bg:
        return api_error(bg_res, status_code=400)

    try:
        units_required = int(data.get('units_required', 1))
        if units_required <= 0 or units_required > 20:
            return api_error("Units required must be between 1 and 20.", status_code=400)
    except (ValueError, TypeError):
        return api_error("Units required must be a valid number.", status_code=400)

    hospital_name = data.get('hospital_name', '').strip()
    if not hospital_name:
        return api_error("Hospital name is required.", status_code=400)

    hospital_location = data.get('hospital_location', '').strip()
    if not hospital_location:
        return api_error("Hospital location/city is required.", status_code=400)

    contact_number = data.get('contact_number', '').strip()
    is_valid_phone, phone_res = validate_phone(contact_number)
    if not is_valid_phone:
        return api_error(phone_res, status_code=400)

    required_date_str = data.get('required_date', '').strip()
    try:
        required_date = datetime.strptime(required_date_str, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return api_error("Required date must be in YYYY-MM-DD format.", status_code=400)

    emergency_level = data.get('emergency_level', 'Medium').strip().capitalize()
    if emergency_level not in ['Low', 'Medium', 'High', 'Critical']:
        emergency_level = 'Medium'

    additional_information = data.get('additional_information', '').strip() or None

    try:
        new_request = BloodRequest(
            requester_id=current_user.id,
            patient_name=patient_name,
            blood_group=bg_res,
            units_required=units_required,
            hospital_name=hospital_name,
            hospital_location=hospital_location,
            contact_number=phone_res,
            required_date=required_date,
            emergency_level=emergency_level,
            additional_information=additional_information,
            status='Pending'
        )
        db.session.add(new_request)
        db.session.commit()

        # Trigger automatic notification for matching donors
        notified_count = notify_matching_donors(new_request)

        log_activity(
            current_user.id,
            "BLOOD_REQUEST_CREATED",
            f"Blood request created for {units_required} unit(s) of {bg_res} at {hospital_name}. Notified {notified_count} matching donors."
        )

        return api_response(
            data=new_request.to_dict(include_private=True),
            message=f"Blood request submitted successfully. Notified {notified_count} matching donor(s).",
            status_code=201
        )
    except Exception as e:
        db.session.rollback()
        return api_error(f"Failed to submit blood request: {str(e)}", status_code=500)

@request_bp.route('', methods=['GET'])
@authenticated_user
def get_requests(current_user):
    """
    Lists blood requests with filters.
    Privacy rule:
    Only admins or the creator see full private patient details; others see masked details.
    """
    blood_group = request.args.get('blood_group', '').strip().upper()
    status = request.args.get('status', '').strip()
    emergency_level = request.args.get('emergency_level', '').strip()
    page = request.args.get('page', 1)
    per_page = request.args.get('per_page', 10)

    query = BloodRequest.query

    if blood_group:
        query = query.filter(BloodRequest.blood_group == blood_group)
    if status:
        query = query.filter(BloodRequest.status == status)
    if emergency_level:
        query = query.filter(BloodRequest.emergency_level == emergency_level)

    query = query.order_by(BloodRequest.created_at.desc())
    pagination = paginate_query(query, page=page, per_page=per_page)

    results = []
    for req in pagination['items']:
        is_owner_or_admin = (current_user.role == 'admin') or (current_user.id == req.requester_id)
        results.append(req.to_dict(include_private=is_owner_or_admin))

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

@request_bp.route('/my-requests', methods=['GET'])
@requester_required
def get_my_requests(current_user):
    """Returns all requests raised by the currently logged-in requester with response counts."""
    requests = BloodRequest.query.filter_by(
        requester_id=current_user.id
    ).order_by(BloodRequest.created_at.desc()).all()

    data = []
    for req in requests:
        req_dict = req.to_dict(include_private=True)
        # Responses breakdown
        responses = DonorResponse.query.filter_by(request_id=req.id).all()
        accepted_count = sum(1 for r in responses if r.response_status == 'Accepted')
        rejected_count = sum(1 for r in responses if r.response_status == 'Rejected')
        req_dict['accepted_count'] = accepted_count
        req_dict['rejected_count'] = rejected_count
        req_dict['total_responses'] = len(responses)
        data.append(req_dict)

    return api_response(data={'requests': data})

@request_bp.route('/<int:request_id>', methods=['GET'])
@authenticated_user
def get_request_by_id(current_user, request_id):
    """
    Retrieves full details of a blood request.
    Patient privacy enforced: Never allow an unauthorized requester to access another requester's private patient info.
    """
    req = BloodRequest.query.get(request_id)
    if not req:
        return api_error("Blood request not found.", status_code=404)

    # Authorized if admin, the requester themselves, or a donor who was matched
    is_owner_or_admin = (current_user.role == 'admin') or (current_user.id == req.requester_id)
    is_donor = (current_user.role == 'donor')

    # Requesters who don't own the request CANNOT see private details
    if current_user.role == 'requester' and current_user.id != req.requester_id:
        return api_error("Access forbidden: You cannot access another requester's private patient details.", status_code=403)

    data = req.to_dict(include_private=(is_owner_or_admin or is_donor))

    # Also include responses if owner or admin
    if is_owner_or_admin:
        responses = DonorResponse.query.filter_by(request_id=req.id).all()
        data['responses'] = [r.to_dict() for r in responses]

    return api_response(data=data)

@request_bp.route('/<int:request_id>/status', methods=['PUT'])
@authenticated_user
def update_request_status(current_user, request_id):
    """
    Updates status of a blood request.
    Requesters can only cancel their own pending/in-progress request.
    Admins can set status to any valid state.
    """
    req = BloodRequest.query.get(request_id)
    if not req:
        return api_error("Blood request not found.", status_code=404)

    data = request.get_json() or {}
    new_status = data.get('status', '').strip()

    if new_status not in VALID_REQUEST_STATUSES:
        return api_error(f"Invalid status. Allowed: {', '.join(VALID_REQUEST_STATUSES)}", status_code=400)

    if current_user.role != 'admin':
        # Requester only allowed to cancel their own request
        if current_user.id != req.requester_id:
            return api_error("Unauthorized to modify this request.", status_code=403)
        if new_status != 'Cancelled':
            return api_error("Requesters can only set request status to 'Cancelled'.", status_code=403)
        if req.status in ['Completed', 'Cancelled']:
            return api_error(f"Cannot cancel a request that is already {req.status}.", status_code=400)

    old_status = req.status
    req.status = new_status
    db.session.commit()

    log_activity(
        current_user.id,
        "REQUEST_STATUS_UPDATED",
        f"Blood request #{req.id} status changed from {old_status} to {new_status}."
    )

    return api_response(data=req.to_dict(include_private=True), message=f"Request status updated to {new_status}.")

@request_bp.route('/<int:request_id>', methods=['DELETE'])
@authenticated_user
def delete_or_cancel_request(current_user, request_id):
    """Cancels a pending request (alias for DELETE)."""
    req = BloodRequest.query.get(request_id)
    if not req:
        return api_error("Blood request not found.", status_code=404)

    if current_user.role != 'admin' and current_user.id != req.requester_id:
        return api_error("Unauthorized to cancel this request.", status_code=403)

    req.status = 'Cancelled'
    db.session.commit()

    log_activity(current_user.id, "REQUEST_CANCELLED", f"Blood request #{req.id} cancelled.")
    return api_response(message="Blood request cancelled successfully.")
