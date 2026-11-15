from flask import Blueprint, request
from app.extensions import db
from app.models.user import User
from app.models.donor import Donor
from app.models.blood_request import BloodRequest
from app.models.donor_response import DonorResponse
from app.models.donation import Donation
from app.utils.responses import api_response, api_error
from app.utils.decorators import role_required, donor_required, admin_required, authenticated_user
from app.utils.validators import validate_blood_group, validate_age, validate_phone
from app.utils.helpers import log_activity, paginate_query
from app.services.matching_service import get_compatible_donor_groups

donor_bp = Blueprint('donors', __name__, url_prefix='/api/donors')

@donor_bp.route('/search', methods=['GET'])
def search_donors():
    """
    Public search for blood donors.
    Security & Privacy rule:
    Only verified, available donors with active accounts appear.
    If donor has not granted contact consent, phone/email are hidden.
    """
    blood_group = request.args.get('blood_group', '').strip().upper()
    city = request.args.get('city', '').strip()
    area = request.args.get('area', '').strip()
    page = request.args.get('page', 1)
    per_page = request.args.get('per_page', 12)

    query = Donor.query.join(User, Donor.user_id == User.id).filter(
        Donor.verification_status == 'Verified',
        Donor.availability_status == True,
        User.is_active == True
    )

    if blood_group:
        query = query.filter(Donor.blood_group == blood_group)
    if city:
        query = query.filter(User.city.ilike(f"%{city}%"))
    if area:
        query = query.filter(Donor.area.ilike(f"%{area}%"))

    query = query.order_by(Donor.created_at.desc())
    pagination = paginate_query(query, page=page, per_page=per_page)

    donors_list = [d.to_dict(include_sensitive=False) for d in pagination['items']]

    return api_response(data={
        'donors': donors_list,
        'pagination': {
            'page': pagination['page'],
            'per_page': pagination['per_page'],
            'total': pagination['total'],
            'pages': pagination['pages'],
            'has_next': pagination['has_next'],
            'has_prev': pagination['has_prev'],
        }
    })

@donor_bp.route('', methods=['GET'])
@admin_required
def get_all_donors(current_user):
    """Admin route to list all registered donors with filters and pagination."""
    blood_group = request.args.get('blood_group', '').strip().upper()
    city = request.args.get('city', '').strip()
    status = request.args.get('verification_status', '').strip()
    search = request.args.get('search', '').strip()
    page = request.args.get('page', 1)
    per_page = request.args.get('per_page', 15)

    query = Donor.query.join(User, Donor.user_id == User.id)

    if blood_group:
        query = query.filter(Donor.blood_group == blood_group)
    if city:
        query = query.filter(User.city.ilike(f"%{city}%"))
    if status:
        query = query.filter(Donor.verification_status == status)
    if search:
        query = query.filter(
            db.or_(
                User.full_name.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%"),
                User.phone.ilike(f"%{search}%"),
                Donor.area.ilike(f"%{search}%")
            )
        )

    query = query.order_by(Donor.created_at.desc())
    pagination = paginate_query(query, page=page, per_page=per_page)

    items = [d.to_dict(include_sensitive=True) for d in pagination['items']]
    return api_response(data={
        'donors': items,
        'pagination': {
            'page': pagination['page'],
            'per_page': pagination['per_page'],
            'total': pagination['total'],
            'pages': pagination['pages'],
            'has_next': pagination['has_next'],
            'has_prev': pagination['has_prev'],
        }
    })

@donor_bp.route('/<int:donor_id>', methods=['GET'])
@authenticated_user
def get_donor_by_id(current_user, donor_id):
    """Retrieves specific donor details with privacy control."""
    donor = Donor.query.get(donor_id)
    if not donor:
        return api_error("Donor not found.", status_code=404)

    # Allow full details if requester is admin or the donor themselves
    is_authorized = (current_user.role == 'admin') or (current_user.id == donor.user_id)
    return api_response(data=donor.to_dict(include_sensitive=is_authorized))

@donor_bp.route('/<int:donor_id>', methods=['PUT'])
@authenticated_user
def update_donor(current_user, donor_id):
    """
    Updates donor profile.
    Only the donor owner or an admin can perform this update.
    """
    donor = Donor.query.get(donor_id)
    if not donor:
        return api_error("Donor not found.", status_code=404)

    # Permission check: Never allow a donor to edit another donor's profile
    if current_user.role != 'admin' and current_user.id != donor.user_id:
        return api_error("You are not authorized to update another donor's profile.", status_code=403)

    data = request.get_json() or {}

    # Update User fields if provided
    if 'full_name' in data and data['full_name'].strip():
        donor.user.full_name = data['full_name'].strip()
    if 'phone' in data:
        is_val, phone_res = validate_phone(data['phone'])
        if is_val:
            donor.user.phone = phone_res
    if 'city' in data and data['city'].strip():
        donor.user.city = data['city'].strip()

    # Update Donor fields
    if 'age' in data:
        is_val, age_res = validate_age(data['age'])
        if not is_val:
            return api_error(age_res, status_code=400)
        donor.age = age_res

    if 'blood_group' in data and data['blood_group'].strip():
        is_val, bg_res = validate_blood_group(data['blood_group'])
        if not is_val:
            return api_error(bg_res, status_code=400)
        donor.blood_group = bg_res

    if 'area' in data and data['area'].strip():
        donor.area = data['area'].strip()

    if 'gender' in data:
        donor.gender = data['gender'].strip() or None

    if 'availability_status' in data:
        donor.availability_status = bool(data['availability_status'])

    if 'contact_consent' in data:
        donor.contact_consent = bool(data['contact_consent'])

    db.session.commit()
    log_activity(current_user.id, "DONOR_PROFILE_UPDATED", f"Donor profile ID {donor.id} updated.")

    return api_response(data=donor.to_dict(include_sensitive=True), message="Donor profile updated successfully.")

@donor_bp.route('/availability', methods=['PUT'])
@donor_required
def toggle_availability(current_user):
    """Donor quickly updates their availability status (available/unavailable)."""
    donor = current_user.donor_profile
    if not donor:
        return api_error("Donor profile not found.", status_code=404)

    data = request.get_json() or {}
    if 'availability_status' in data:
        donor.availability_status = bool(data['availability_status'])
    else:
        donor.availability_status = not donor.availability_status

    db.session.commit()
    status_text = "Available" if donor.availability_status else "Unavailable"
    log_activity(current_user.id, "AVAILABILITY_CHANGED", f"Donor marked as {status_text}.")

    return api_response(
        data={'availability_status': donor.availability_status},
        message=f"Availability status set to {status_text}."
    )

@donor_bp.route('/my-requests', methods=['GET'])
@donor_required
def get_donor_matching_requests(current_user):
    """
    Returns requests that match this donor's blood group and are in active status,
    plus records of whether this donor has already accepted or rejected them.
    """
    donor = current_user.donor_profile
    if not donor:
        return api_error("Donor profile not found.", status_code=404)

    # Recipient blood groups that CAN RECEIVE from this donor:
    # If donor is O-, they can donate to all.
    # We query requests where recipient's blood group compatibility includes donor.blood_group.
    # Or in our dictionary: COMPATIBLE_DONORS_FOR_RECIPIENT[req.blood_group] contains donor.blood_group
    all_requests = BloodRequest.query.filter(
        BloodRequest.status.in_(['Pending', 'In Progress', 'Accepted'])
    ).order_by(BloodRequest.required_date.asc(), BloodRequest.created_at.desc()).all()

    # Filter by blood group compatibility
    matching_requests = []
    for req in all_requests:
        compatible_donors = get_compatible_donor_groups(req.blood_group)
        if donor.blood_group in compatible_donors:
            # Check if this donor already responded
            existing_response = DonorResponse.query.filter_by(
                request_id=req.id,
                donor_id=donor.id
            ).first()

            req_data = req.to_dict(include_private=True)
            req_data['my_response'] = existing_response.response_status if existing_response else None
            req_data['my_response_id'] = existing_response.id if existing_response else None
            matching_requests.append(req_data)

    return api_response(data={'matching_requests': matching_requests})

@donor_bp.route('/history', methods=['GET'])
@donor_required
def get_donor_history(current_user):
    """Returns response history and verified donation history for the current donor."""
    donor = current_user.donor_profile
    if not donor:
        return api_error("Donor profile not found.", status_code=404)

    # Responses
    responses = DonorResponse.query.filter_by(donor_id=donor.id).order_by(DonorResponse.responded_at.desc()).all()
    # Confirmed donations
    donations = Donation.query.filter_by(donor_id=donor.id).order_by(Donation.donation_date.desc()).all()

    return api_response(data={
        'responses': [r.to_dict() for r in responses],
        'donations': [d.to_dict() for d in donations],
        'total_donations': len(donations),
    })
