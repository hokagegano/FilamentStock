"""
Modèle Color (Couleur de filament)
"""

from datetime import datetime
from app import db


class Color(db.Model):
    """Couleur de filament"""

    __tablename__ = "colors"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    hex_code = db.Column(db.String(7), nullable=True)  # #FF5733
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relations
    spools = db.relationship(
        "Spool", backref="color", lazy="dynamic", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Color {self.name}>"

    def to_dict(self):
        """Convertir en dictionnaire pour API"""
        return {
            "id": self.id,
            "name": self.name,
            "hex_code": self.hex_code,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
