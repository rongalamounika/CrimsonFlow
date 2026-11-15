from datetime import datetime
from app.extensions import db, bcrypt

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(191), nullable=False, unique=True, index=True)
    phone = db.Column(db.String(20), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, index=True)  # 'donor', 'requester', 'admin'
    city = db.Column(db.String(100), nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    donor_profile = db.relationship('Donor', back_populates='user', uselist=False, cascade='all, delete-orphan')
    admin_profile = db.relationship('Admin', back_populates='user', uselist=False, cascade='all, delete-orphan')
    blood_requests = db.relationship('BloodRequest', back_populates='requester', lazy='dynamic')
    notifications = db.relationship('Notification', back_populates='user', cascade='all, delete-orphan', lazy='dynamic')
    activity_logs = db.relationship('ActivityLog', back_populates='user', lazy='dynamic')

    def set_password(self, password):
        """Hashes password using bcrypt."""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        """Verifies plain password against stored bcrypt hash."""
        return bcrypt.check_password_hash(self.password_hash, password)

    def to_dict(self):
        """Returns public user dictionary without sensitive fields."""
        data = {
            'id': self.id,
            'full_name': self.full_name,
            'email': self.email,
            'phone': self.phone,
            'role': self.role,
            'city': self.city,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if self.donor_profile:
            data['donor_id'] = self.donor_profile.id
            data['blood_group'] = self.donor_profile.blood_group
            data['verification_status'] = self.donor_profile.verification_status
            data['availability_status'] = self.donor_profile.availability_status
        return data
