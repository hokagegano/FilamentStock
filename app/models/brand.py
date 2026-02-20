"""
Modèle Brand (Marque de filament)
"""

from datetime import datetime
from app import db


class Brand(db.Model):
    """Marque de filament"""

    __tablename__ = "brands"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    website = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relations
    spools = db.relationship(
        "Spool", backref="brand", lazy="dynamic", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Brand {self.name}>"

    def to_dict(self):
        """Convertir en dictionnaire pour API"""
        return {
            "id": self.id,
            "name": self.name,
            "website": self.website,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
