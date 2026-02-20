"""
Modèle UsageHistory (Historique d'utilisation des bobines)
"""

from datetime import datetime
from app import db


class UsageHistory(db.Model):
    """Historique d'utilisation d'une bobine"""

    __tablename__ = "usage_history"

    id = db.Column(db.Integer, primary_key=True)
    spool_id = db.Column(
        db.Integer, db.ForeignKey("spools.id"), nullable=False, index=True
    )

    weight_used = db.Column(db.Float, nullable=False)  # grammes
    usage_date = db.Column(
        db.DateTime, default=datetime.utcnow, nullable=False, index=True
    )
    project_name = db.Column(db.String(100), nullable=True)
    notes = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<UsageHistory Spool#{self.spool_id} {self.weight_used}g>"

    def to_dict(self):
        """Convertir en dictionnaire pour API"""
        return {
            "id": self.id,
            "spool_id": self.spool_id,
            "weight_used": self.weight_used,
            "usage_date": self.usage_date.isoformat() if self.usage_date else None,
            "project_name": self.project_name,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
