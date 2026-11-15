import re
from email_validator import validate_email, EmailNotValidError

VALID_BLOOD_GROUPS = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
VALID_EMERGENCY_LEVELS = ['Low', 'Medium', 'High', 'Critical']
VALID_ROLES = ['donor', 'requester', 'admin']
VALID_REQUEST_STATUSES = ['Pending', 'Accepted', 'Rejected', 'In Progress', 'Completed', 'Cancelled']
VALID_VERIFICATION_STATUSES = ['Pending', 'Verified', 'Rejected']

def validate_email_format(email):
    """Validates email format using email-validator."""
    if not email or not isinstance(email, str):
        return False, "Email address is required."
    try:
        validated = validate_email(email.strip(), check_deliverability=False)
        return True, validated.normalized
    except EmailNotValidError as e:
        return False, str(e)

def validate_password_strength(password):
    """Validates minimum password requirements (at least 6 chars)."""
    if not password or len(password) < 6:
        return False, "Password must be at least 6 characters long."
    return True, None

def validate_blood_group(blood_group):
    """Validates if blood group is one of standard 8."""
    if not blood_group or blood_group.strip().upper() not in VALID_BLOOD_GROUPS:
        return False, f"Invalid blood group. Allowed: {', '.join(VALID_BLOOD_GROUPS)}"
    return True, blood_group.strip().upper()

def validate_phone(phone):
    """Basic phone number validation."""
    if not phone or len(str(phone).strip()) < 7:
        return False, "A valid phone number is required (min 7 digits)."
    return True, str(phone).strip()

def validate_age(age):
    """Validates donor age (must be between 18 and 65)."""
    try:
        age_int = int(age)
        if age_int < 18 or age_int > 65:
            return False, "Donor must be between 18 and 65 years old to donate blood."
        return True, age_int
    except (ValueError, TypeError):
        return False, "Age must be a valid number."

def validate_emergency_level(level):
    allowed_levels = ["Low", "Medium", "High", "Critical"]

    if not level:
        return False

    return level in allowed_levels
