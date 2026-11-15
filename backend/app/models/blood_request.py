from datetime import datetime
from app.extensions import db

class BloodRequest(db.Model):
    __tablename__ = 'blood_requests'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='RESTRICT'), nullable=False)
    patient_name = db.Column(db.String(150), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False, index=True)
    units_required = db.Column(db.Integer, default=1, nullable=False)
    hospital_name = db.Column(db.String(200), nullable=False)
    hospital_location = db.Column(db.String(255), nullable=False)
    contact_number = db.Column(db.String(20), nullable=False)
    required_date = db.Column(db.Date, nullable=False, index=True)
    emergency_level = db.Column(db.String(20), default='Medium', nullable=False)  # 'Low', 'Medium', 'High', 'Critical'
    additional_information = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='Pending', nullable=False, index=True)  # 'Pending', 'Accepted', 'Rejected', 'In Progress', 'Completed', 'Cancelled'
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    requester = db.relationship('User', back_populates='blood_requests')
    donor_responses = db.relationship('DonorResponse', back_populates='request', cascade='all, delete-orphan', lazy='dynamic')
    donations = db.relationship('Donation', back_populates='request', lazy='dynamic')

    def to_dict(self, include_private=True):
        """Serializes request to dict. Respects patient privacy for public/unauthorized viewers."""
        data = {
            'id': self.id,
            'requester_id': self.requester_id,
            'requester_name': self.requester.full_name if self.requester else None,
            'requester_city': self.requester.city if self.requester else None,
            'blood_group': self.blood_group,
            'units_required': self.units_required,
            'hospital_name': self.hospital_name,
            'hospital_location': self.hospital_location,
            'required_date': self.required_date.isoformat() if self.required_date else None,
            'emergency_level': self.emergency_level,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

        if include_private:
            data['patient_name'] = self.patient_name
            data['contact_number'] = self.contact_number
            data['additional_information'] = self.additional_information
        else:
            # Mask sensitive patient details for unauthenticated preview
            data['patient_name'] = self.patient_name[0] + '***' if self.patient_name else 'Confidential'
            data['contact_number'] = '***-***-' + self.contact_number[-4:] if len(self.contact_number) >= 4 else '***'
            data['additional_information'] = None

        return data
