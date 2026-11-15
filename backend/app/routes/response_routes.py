from datetime import datetime
from flask import Blueprint, request
from app.extensions import db
from app.models.donor_response import DonorResponse
from app.models.blood_request import BloodRequest
from app.models.donor import Donor
from app.utils.responses import api_response, api_error
from app.utils.decorators import role_required, donor_required, authenticated_user
from app.utils.helpers import log_activity
from app.services.notification_service import create_notification

response_bp = Blueprint('responses', __name__, url_prefix='/api/responses')

@response_bp.route('', methods=['POST'])
@donor_required
def respond_to_request(current_user):
    """
    Donor accepts or rejects a matching blood request.
    Important constraint: A donor accepting a request must NOT automatically mark it as completed.
    It records the donor's response and updates the request status to 'In Progress' or 'Accepted' if pending.
    """
    donor = current_user.donor_profile
    if not donor:
        return api_error("Donor profile not found.", status_code=404)

    data = request.get_json() or {}
    request_id = data.get('request_id')
    response_status = data.get('response_status', '').strip().capitalize()  # 'Accepted' or 'Rejected'
    response_message = data.get('response_message', '').strip() or None

    if not request_id:
        return api_error("Request ID is required.", status_code=400)

    if response_status not in ['Accepted', 'Rejected']:
        return api_error("Response status must be 'Accepted' or 'Rejected'.", status_code=400)

    blood_req = BloodRequest.query.get(request_id)
    if not blood_req:
        return api_error("Blood request not found.", status_code=404)

    if blood_req.status in ['Completed', 'Cancelled']:
        return api_error(f"Cannot respond to a request that is already {blood_req.status}.", status_code=400)

    # Check for existing response by this donor
    existing = DonorResponse.query.filter_by(
        request_id=blood_req.id,
        donor_id=donor.id
    ).first()

    if existing:
        # Update existing response
        existing.response_status = response_status
        existing.response_message = response_message
        existing.responded_at = datetime.utcnow()
        response_record = existing
    else:
        response_record = DonorResponse(
            request_id=blood_req.id,
            donor_id=donor.id,
            response_status=response_status,
            response_message=response_message,
            responded_at=datetime.utcnow()
        )
        db.session.add(response_record)

    # If accepted and request is still pending, advance request status to 'In Progress'
    if response_status == 'Accepted' and blood_req.status == 'Pending':
        blood_req.status = 'In Progress'

    db.session.commit()

    # Notify the requester about the donor's response
    if response_status == 'Accepted':
        contact_info = (
            f"Phone: {current_user.phone}"
            if donor.contact_consent
            else "Donor has chosen not to display direct phone number in public, but responded affirmatively."
        )
        notif_msg = (
            f"Great news! Donor {current_user.full_name} ({donor.blood_group}) accepted your blood request for "
            f"patient {blood_req.patient_name} at {blood_req.hospital_name}. {contact_info}"
        )
    else:
        notif_msg = (
            f"Donor {current_user.full_name} was unable to accept your blood request for {blood_req.patient_name}."
        )

    create_notification(
        user_id=blood_req.requester_id,
        title=f"Donor Response: Request #{blood_req.id}",
        message=notif_msg,
        notification_type='response_update'
    )

    log_activity(
        current_user.id,
        "DONOR_RESPONDED",
        f"Donor {current_user.email} marked request #{blood_req.id} as '{response_status}'."
    )

    return api_response(
        data=response_record.to_dict(),
        message=f"You have successfully marked this request as {response_status}.",
        status_code=200
    )

@response_bp.route('', methods=['GET'])
@authenticated_user
def get_responses(current_user):
    """
    Retrieves responses for a specific blood request or for the authenticated donor.
    Access control:
    - Admin: can query any
    - Requester: can query responses for requests they own
    - Donor: can query responses they gave
    """
    request_id = request.args.get('request_id')
    donor_id = request.args.get('donor_id')

    query = DonorResponse.query

    if request_id:
        req = BloodRequest.query.get(request_id)
        if not req:
            return api_error("Blood request not found.", status_code=404)
        if current_user.role != 'admin' and current_user.id != req.requester_id:
            return api_error("Unauthorized to view responses for this request.", status_code=403)
        query = query.filter_by(request_id=req.id)

    elif donor_id:
        donor = Donor.query.get(donor_id)
        if not donor:
            return api_error("Donor not found.", status_code=404)
        if current_user.role != 'admin' and current_user.id != donor.user_id:
            return api_error("Unauthorized to view responses for this donor.", status_code=403)
        query = query.filter_by(donor_id=donor.id)

    else:
        if current_user.role == 'donor' and current_user.donor_profile:
            query = query.filter_by(donor_id=current_user.donor_profile.id)
        elif current_user.role == 'admin':
            pass
        else:
            return api_error("Please specify a request_id.", status_code=400)

    responses = query.order_by(DonorResponse.responded_at.desc()).all()
    return api_response(data={'responses': [r.to_dict() for r in responses]})

@response_bp.route('/<int:response_id>', methods=['PUT'])
@donor_required
def update_response(current_user, response_id):
    """Allows donor to update their response status or message."""
    donor = current_user.donor_profile
    resp = DonorResponse.query.get(response_id)
    if not resp:
        return api_error("Response not found.", status_code=404)

    if resp.donor_id != donor.id and current_user.role != 'admin':
        return api_error("Unauthorized to modify this response.", status_code=403)

    data = request.get_json() or {}
    if 'response_status' in data:
        st = data['response_status'].strip().capitalize()
        if st in ['Accepted', 'Rejected']:
            resp.response_status = st

    if 'response_message' in data:
        resp.response_message = data['response_message'].strip() or None

    resp.responded_at = datetime.utcnow()
    db.session.commit()

    return api_response(data=resp.to_dict(), message="Response updated successfully.")
