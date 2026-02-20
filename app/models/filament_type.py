"""
Modèle FilamentType (Type de filament)
"""

from datetime import datetime
from app import db


class FilamentType(db.Model):
    """Type de filament (PLA, ABS, PETG, etc.)"""

    __tablename__ = "filament_types"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    print_temp_min = db.Column(db.Integer, nullable=True)  # °C
    print_temp_max = db.Column(db.Integer, nullable=True)  # °C
    bed_temp = db.Column(db.Integer, nullable=True)  # °C
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relations
    spools = db.relationship(
        "Spool", backref="filament_type", lazy="dynamic", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<FilamentType {self.name}>"

    def to_dict(self):
        """Convertir en dictionnaire pour API"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "print_temp_min": self.print_temp_min,
            "print_temp_max": self.print_temp_max,
            "bed_temp": self.bed_temp,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
