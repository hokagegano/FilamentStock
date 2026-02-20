"""
Modèle AMSHistory - Historique d'utilisation des AMS
"""

from datetime import datetime
from app import db


class AMSHistory(db.Model):
    """Modèle représentant l'historique d'utilisation d'un slot AMS"""

    __tablename__ = "ams_history"

    id = db.Column(db.Integer, primary_key=True)
    ams_slot_id = db.Column(
        db.Integer, db.ForeignKey("ams_slots.id", ondelete="CASCADE"), nullable=False
    )
    spool_id = db.Column(
        db.Integer, db.ForeignKey("spools.id", ondelete="CASCADE"), nullable=False
    )
    loaded_at = db.Column(db.DateTime, nullable=False)  # Quand chargé
    unloaded_at = db.Column(db.DateTime, nullable=True)  # Quand retiré (null si actif)
    weight_start = db.Column(db.Float, nullable=False)  # Poids initial au chargement
    weight_end = db.Column(db.Float, nullable=True)  # Poids final au retrait
    weight_consumed = db.Column(
        db.Float, nullable=True
    )  # Calculé: weight_start - weight_end
    notes = db.Column(db.Text, nullable=True)  # Raison du retrait, etc.

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relations
    ams_slot = db.relationship("AMSSlot", back_populates="history_entries")
    spool = db.relationship("Spool", back_populates="ams_history_entries")

    def __repr__(self):
        return f"<AMSHistory Slot{self.ams_slot_id} Spool{self.spool_id}>"

    @property
    def duration_hours(self):
        """Durée d'utilisation en heures"""
        if not self.unloaded_at:
            # Encore chargé, calculer depuis loaded_at jusqu'à maintenant
            return (datetime.utcnow() - self.loaded_at).total_seconds() / 3600
        return (self.unloaded_at - self.loaded_at).total_seconds() / 3600

    @property
    def is_active(self):
        """True si la bobine est encore chargée"""
        return self.unloaded_at is None

    def calculate_consumed(self):
        """Calculer et mettre à jour le poids consommé"""
        if self.weight_end is not None and self.weight_start is not None:
            self.weight_consumed = self.weight_start - self.weight_end
        return self.weight_consumed

    def to_dict(self):
        """Convertir en dictionnaire pour l'API"""
        return {
            "id": self.id,
            "ams_slot_id": self.ams_slot_id,
            "spool_id": self.spool_id,
            "spool_name": (
                f"{self.spool.brand.name} - {self.spool.color.name}"
                if self.spool
                else None
            ),
            "printer_name": (
                self.ams_slot.ams.printer.name
                if self.ams_slot and self.ams_slot.ams and self.ams_slot.ams.printer
                else None
            ),
            "ams_number": (
                self.ams_slot.ams.ams_number
                if self.ams_slot and self.ams_slot.ams
                else None
            ),
            "slot_number": self.ams_slot.slot_number if self.ams_slot else None,
            "loaded_at": self.loaded_at.isoformat() if self.loaded_at else None,
            "unloaded_at": self.unloaded_at.isoformat() if self.unloaded_at else None,
            "weight_start": self.weight_start,
            "weight_end": self.weight_end,
            "weight_consumed": self.weight_consumed,
            "duration_hours": round(self.duration_hours, 2)
            if self.duration_hours
            else None,
            "is_active": self.is_active,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
