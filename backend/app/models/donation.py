from datetime import datetime
from app.extensions import db

class Donation(db.Model):
    __tablename__ = 'donations'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    request_id = db.Column(db.Integer, db.ForeignKey('blood_requests.id', ondelete='RESTRICT'), nullable=False)
    donor_id = db.Column(db.Integer, db.ForeignKey('donors.id', ondelete='RESTRICT'), nullable=False)
    units_donated = db.Column(db.Integer, default=1, nullable=False)
    donation_date = db.Column(db.Date, nullable=False)
    hospital_name = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default='Completed', nullable=False)  # 'Completed', 'Verified'
    verified_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    request = db.relationship('BloodRequest', back_populates='donations')
    donor = db.relationship('Donor', back_populates='donations')
    verifier = db.relationship('User', foreign_keys=[verified_by])

    def to_dict(self):
        return {
            'id': self.id,
            'request_id': self.request_id,
            'donor_id': self.donor_id,
            'donor_name': self.donor.user.full_name if (self.donor and self.donor.user) else None,
            'donor_blood_group': self.donor.blood_group if self.donor else None,
            'patient_name': self.request.patient_name if self.request else None,
            'units_donated': self.units_donated,
            'donation_date': self.donation_date.isoformat() if self.donation_date else None,
            'hospital_name': self.hospital_name,
            'status': self.status,
            'verified_by_id': self.verified_by,
            'verified_by_name': self.verifier.full_name if self.verifier else 'System Admin',
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
