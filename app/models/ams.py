"""
Modèle AMS - Automatic Material System
"""

from datetime import datetime
from app import db


class AMS(db.Model):
    """Modèle représentant un système AMS d'une imprimante"""

    __tablename__ = "ams"

    id = db.Column(db.Integer, primary_key=True)
    printer_id = db.Column(
        db.Integer, db.ForeignKey("printers.id", ondelete="CASCADE"), nullable=False
    )
    ams_number = db.Column(db.Integer, nullable=False, default=1)  # 1-4 pour multi-AMS
    slot_count = db.Column(db.Integer, nullable=False, default=4)  # Nombre de slots
    ha_entity_suffix = db.Column(
        db.String(50), nullable=True
    )  # Ex: "ams_1" pour sensor.p1p_ams_1_...
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relations
    printer = db.relationship("Printer", back_populates="ams_units")
    slots = db.relationship(
        "AMSSlot", back_populates="ams", cascade="all, delete-orphan", lazy="select"
    )

    def __repr__(self):
        return f"<AMS {self.printer.name if self.printer else 'Unknown'} - AMS {self.ams_number}>"

    @property
    def name(self):
        """Nom d'affichage de l'AMS"""
        return f"AMS {self.ams_number}"

    @property
    def occupied_slots_count(self):
        """Nombre de slots occupés"""
        return sum(1 for slot in self.slots if slot.spool_id is not None)

    @property
    def empty_slots_count(self):
        """Nombre de slots vides"""
        return len(self.slots) - self.occupied_slots_count

    def to_dict(self):
        """Convertir en dictionnaire pour l'API"""
        return {
            "id": self.id,
            "printer_id": self.printer_id,
            "printer_name": self.printer.name if self.printer else None,
            "ams_number": self.ams_number,
            "slot_count": self.slot_count,
            "occupied_slots": self.occupied_slots_count,
            "empty_slots": self.empty_slots_count,
            "ha_entity_suffix": self.ha_entity_suffix,
            "is_active": self.is_active,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
