from datetime import datetime
from app.extensions import db

class DonorResponse(db.Model):
    __tablename__ = 'donor_responses'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    request_id = db.Column(db.Integer, db.ForeignKey('blood_requests.id', ondelete='CASCADE'), nullable=False)
    donor_id = db.Column(db.Integer, db.ForeignKey('donors.id', ondelete='CASCADE'), nullable=False)
    response_status = db.Column(db.String(20), nullable=False)  # 'Accepted', 'Rejected'
    response_message = db.Column(db.Text, nullable=True)
    responded_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        db.UniqueConstraint('request_id', 'donor_id', name='uq_request_donor'),
    )

    # Relationships
    request = db.relationship('BloodRequest', back_populates='donor_responses')
    donor = db.relationship('Donor', back_populates='responses')

    def to_dict(self):
        """Serializes donor response with donor contact if consented."""
        donor_user = self.donor.user if self.donor else None
        donor_data = {
            'id': self.donor.id if self.donor else None,
            'full_name': donor_user.full_name if donor_user else None,
            'blood_group': self.donor.blood_group if self.donor else None,
            'city': donor_user.city if donor_user else None,
            'area': self.donor.area if self.donor else None,
            'contact_consent': self.donor.contact_consent if self.donor else False,
            'phone': donor_user.phone if (donor_user and self.donor.contact_consent) else 'Contact hidden (No consent)',
            'email': donor_user.email if (donor_user and self.donor.contact_consent) else 'Email hidden (No consent)',
        } if self.donor else None

        return {
            'id': self.id,
            'request_id': self.request_id,
            'donor_id': self.donor_id,
            'response_status': self.response_status,
            'response_message': self.response_message,
            'responded_at': self.responded_at.isoformat() if self.responded_at else None,
            'donor': donor_data,
            'request': {
                'id': self.request.id,
                'patient_name': self.request.patient_name,
                'blood_group': self.request.blood_group,
                'units_required': self.request.units_required,
                'hospital_name': self.request.hospital_name,
                'hospital_location': self.request.hospital_location,
                'required_date': self.request.required_date.isoformat() if self.request.required_date else None,
                'emergency_level': self.request.emergency_level,
                'status': self.request.status,
            } if self.request else None
        }
