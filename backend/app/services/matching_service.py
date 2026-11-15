from app.extensions import db
from app.models.donor import Donor
from app.models.user import User
from app.models.notification import Notification

# Medically appropriate Red Blood Cell compatibility reference:
# Key: Recipient/Patient blood group
# Value: List of compatible donor blood groups the recipient can receive from
COMPATIBLE_DONORS_FOR_RECIPIENT = {
    'O-': ['O-'],
    'O+': ['O+', 'O-'],
    'A-': ['A-', 'O-'],
    'A+': ['A+', 'A-', 'O+', 'O-'],
    'B-': ['B-', 'O-'],
    'B+': ['B+', 'B-', 'O+', 'O-'],
    'AB-': ['AB-', 'A-', 'B-', 'O-'],
    'AB+': ['AB+', 'AB-', 'A+', 'A-', 'B+', 'B-', 'O+', 'O-'],  # Universal recipient
}

# Key: Donor blood group
# Value: List of recipient blood groups this donor can safely donate to
CAN_DONATE_TO_RECIPIENTS = {
    'O-': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'],  # Universal donor
    'O+': ['O+', 'A+', 'B+', 'AB+'],
    'A-': ['A-', 'A+', 'AB-', 'AB+'],
    'A+': ['A+', 'AB+'],
    'B-': ['B-', 'B+', 'AB-', 'AB+'],
    'B+': ['B+', 'AB+'],
    'AB-': ['AB-', 'AB+'],
    'AB+': ['AB+'],
}

def get_compatible_donor_groups(patient_blood_group):
    """
    Returns list of donor blood groups compatible with the given patient blood group.
    Notice: Medically informational only. Clinical cross-match is always required.
    """
    return COMPATIBLE_DONORS_FOR_RECIPIENT.get(patient_blood_group.strip().upper(), [patient_blood_group])

def get_recipient_groups_for_donor(donor_blood_group):
    """Returns list of recipient blood groups this donor can donate to."""
    return CAN_DONATE_TO_RECIPIENTS.get(donor_blood_group.strip().upper(), [donor_blood_group])

def find_matching_donors(blood_request, limit=None):
    """
    Finds verified, available donors with active accounts whose blood group
    is compatible with the patient's blood group.
    Prioritizes donors matching the requester/hospital city.
    """
    compatible_groups = get_compatible_donor_groups(blood_request.blood_group)

    query = Donor.query.join(User, Donor.user_id == User.id).filter(
        Donor.blood_group.in_(compatible_groups),
        Donor.verification_status == 'Verified',
        Donor.availability_status == True,
        User.is_active == True
    )

    # Order: first donors in the same city as hospital/requester, then others
    city_filter = (blood_request.requester.city if blood_request.requester else None)
    if city_filter:
        query = query.order_by(
            db.case((User.city == city_filter, 1), else_=2),
            Donor.created_at.desc()
        )
    else:
        query = query.order_by(Donor.created_at.desc())

    if limit:
        query = query.limit(limit)

    return query.all()

def notify_matching_donors(blood_request):
    """
    Creates notification records for all verified and available donors
    who can donate for the given blood request.
    """
    matching_donors = find_matching_donors(blood_request)
    notifications_created = 0

    for donor in matching_donors:
        title = f"Urgent Match: Blood Needed ({blood_request.blood_group})"
        message = (
            f"A patient at {blood_request.hospital_name} ({blood_request.hospital_location}) "
            f"needs {blood_request.units_required} unit(s) of {blood_request.blood_group} blood. "
            f"Emergency Level: {blood_request.emergency_level}. Required date: {blood_request.required_date}. "
            f"Please check your matching requests to accept or decline."
        )
        notif = Notification(
            user_id=donor.user_id,
            title=title,
            message=message,
            notification_type='request_match'
        )
        db.session.add(notif)
        notifications_created += 1

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"[MatchingService Error] Failed to create notifications: {e}")

    return notifications_created
