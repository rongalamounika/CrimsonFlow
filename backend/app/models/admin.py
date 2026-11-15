from datetime import datetime
from app.extensions import db

class Admin(db.Model):
    __tablename__ = 'admin'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True)
    admin_level = db.Column(db.String(50), default='Super Admin', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = db.relationship('User', back_populates='admin_profile')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'admin_level': self.admin_level,
            'full_name': self.user.full_name if self.user else None,
            'email': self.user.email if self.user else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
