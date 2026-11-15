from datetime import datetime, timedelta
from sqlalchemy import func
from app.extensions import db
from app.models.user import User
from app.models.donor import Donor
from app.models.blood_request import BloodRequest
from app.models.donation import Donation
from app.models.donor_response import DonorResponse

def get_admin_dashboard_metrics():
    """Calculates all key metrics for the admin dashboard cards."""
    total_users = User.query.count()
    total_donors = Donor.query.count()
    verified_donors = Donor.query.filter_by(verification_status='Verified').count()
    pending_verifications = Donor.query.filter_by(verification_status='Pending').count()
    rejected_donors = Donor.query.filter_by(verification_status='Rejected').count()

    total_requests = BloodRequest.query.count()
    pending_requests = BloodRequest.query.filter_by(status='Pending').count()
    in_progress_requests = BloodRequest.query.filter_by(status='In Progress').count()
    completed_requests = BloodRequest.query.filter_by(status='Completed').count()
    cancelled_requests = BloodRequest.query.filter_by(status='Cancelled').count()

    total_donations = Donation.query.count()
    total_units_donated = db.session.query(func.coalesce(func.sum(Donation.units_donated), 0)).scalar()

    # Fulfillment rate
    fulfillment_rate = (completed_requests / total_requests * 100) if total_requests > 0 else 0

    return {
        'total_users': total_users,
        'total_donors': total_donors,
        'verified_donors': verified_donors,
        'pending_verifications': pending_verifications,
        'rejected_donors': rejected_donors,
        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'in_progress_requests': in_progress_requests,
        'completed_requests': completed_requests,
        'cancelled_requests': cancelled_requests,
        'total_donations': total_donations,
        'total_units_donated': int(total_units_donated),
        'fulfillment_rate': round(fulfillment_rate, 1),
    }

def get_charts_data():
    """Generates chart payloads for Chart.js in admin dashboard."""
    blood_groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']

    # 1. Blood group distribution across donors
    donor_bg_counts = db.session.query(
        Donor.blood_group, func.count(Donor.id)
    ).group_by(Donor.blood_group).all()
    bg_dict = {bg: 0 for bg in blood_groups}
    for bg, count in donor_bg_counts:
        if bg in bg_dict:
            bg_dict[bg] = count

    # 2. Blood request status breakdown
    statuses = ['Pending', 'Accepted', 'In Progress', 'Completed', 'Cancelled']
    status_counts = db.session.query(
        BloodRequest.status, func.count(BloodRequest.id)
    ).group_by(BloodRequest.status).all()
    status_dict = {st: 0 for st in statuses}
    for st, count in status_counts:
        if st in status_dict:
            status_dict[st] = count

    # 3. Monthly blood requests (last 6 months)
    months = []
    monthly_requests = []
    monthly_donors = []

    today = datetime.utcnow()
    for i in range(5, -1, -1):
        # Calculate month target
        month_date = today - timedelta(days=i * 30)
        year = month_date.year
        month = month_date.month
        month_label = month_date.strftime("%b %Y")
        months.append(month_label)

        # Count requests in this month
        req_count = BloodRequest.query.filter(
            func.extract('year', BloodRequest.created_at) == year,
            func.extract('month', BloodRequest.created_at) == month
        ).count()
        monthly_requests.append(req_count)

        # Count donor registrations in this month
        donor_count = Donor.query.filter(
            func.extract('year', Donor.created_at) == year,
            func.extract('month', Donor.created_at) == month
        ).count()
        monthly_donors.append(donor_count)

    return {
        'blood_groups': {
            'labels': list(bg_dict.keys()),
            'data': list(bg_dict.values())
        },
        'request_status': {
            'labels': list(status_dict.keys()),
            'data': list(status_dict.values())
        },
        'monthly_trends': {
            'labels': months,
            'requests': monthly_requests,
            'donors': monthly_donors
        }
    }
