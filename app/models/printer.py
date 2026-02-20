"""
Modèle Printer - Imprimante 3D
"""

from datetime import datetime
from app import db


class Printer(db.Model):
    """Modèle représentant une imprimante 3D"""

    __tablename__ = "printers"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    model = db.Column(db.String(50), nullable=False)  # P1P, X1C, etc.
    ha_entity_prefix = db.Column(
        db.String(100), nullable=True
    )  # Ex: sensor.p1p_atelier
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relations
    ams_units = db.relationship(
        "AMS", back_populates="printer", cascade="all, delete-orphan", lazy="select"
    )

    def __repr__(self):
        return f"<Printer {self.name} ({self.model})>"

    def to_dict(self):
        """Convertir en dictionnaire pour l'API"""
        return {
            "id": self.id,
            "name": self.name,
            "model": self.model,
            "ha_entity_prefix": self.ha_entity_prefix,
            "is_active": self.is_active,
            "notes": self.notes,
            "ams_count": len(self.ams_units),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
