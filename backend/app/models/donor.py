from datetime import datetime
from app.extensions import db

class Donor(db.Model):
    __tablename__ = 'donors'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True)
    age = db.Column(db.Integer, nullable=False)
    blood_group = db.Column(db.String(5), nullable=False, index=True)
    gender = db.Column(db.String(20), nullable=True)
    area = db.Column(db.String(100), nullable=False, index=True)
    availability_status = db.Column(db.Boolean, default=True, nullable=False, index=True)
    contact_consent = db.Column(db.Boolean, default=True, nullable=False)
    verification_status = db.Column(db.String(20), default='Pending', nullable=False, index=True)
    verified_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = db.relationship('User', back_populates='donor_profile')
    responses = db.relationship('DonorResponse', back_populates='donor', cascade='all, delete-orphan', lazy='dynamic')
    donations = db.relationship('Donation', back_populates='donor', lazy='dynamic')

    def to_dict(self, include_sensitive=False):
        """Returns donor representation with contact info conditionally included based on consent."""
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'full_name': self.user.full_name if self.user else None,
            'email': self.user.email if (self.user and (include_sensitive or self.contact_consent)) else None,
            'phone': self.user.phone if (self.user and (include_sensitive or self.contact_consent)) else None,
            'city': self.user.city if self.user else None,
            'area': self.area,
            'age': self.age,
            'blood_group': self.blood_group,
            'gender': self.gender,
            'availability_status': self.availability_status,
            'contact_consent': self.contact_consent,
            'verification_status': self.verification_status,
            'verified_at': self.verified_at.isoformat() if self.verified_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        return data
