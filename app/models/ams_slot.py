"""
Modèle AMSSlot - Emplacement dans un AMS
"""

from datetime import datetime
from app import db


class AMSSlot(db.Model):
    """Modèle représentant un slot (emplacement) dans un AMS"""

    __tablename__ = "ams_slots"

    id = db.Column(db.Integer, primary_key=True)
    ams_id = db.Column(
        db.Integer, db.ForeignKey("ams.id", ondelete="CASCADE"), nullable=False
    )
    slot_number = db.Column(db.Integer, nullable=False)  # 1-4
    spool_id = db.Column(
        db.Integer, db.ForeignKey("spools.id", ondelete="SET NULL"), nullable=True
    )
    loaded_at = db.Column(db.DateTime, nullable=True)  # Quand la bobine a été chargée
    ha_entity_name = db.Column(
        db.String(200), nullable=True
    )  # Ex: sensor.p1p_ams_1_slot_1_remaining
    last_sync_weight = db.Column(
        db.Float, nullable=True
    )  # Dernier poids synchronisé depuis HA
    last_sync_at = db.Column(
        db.DateTime, nullable=True
    )  # Timestamp de la dernière sync
    is_active = db.Column(
        db.Boolean, default=False, nullable=False
    )  # True si slot occupé
    notes = db.Column(db.Text, nullable=True)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relations
    ams = db.relationship("AMS", back_populates="slots")
    spool = db.relationship("Spool", back_populates="ams_slot")
    history_entries = db.relationship(
        "AMSHistory",
        back_populates="ams_slot",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )

    def __repr__(self):
        return f"<AMSSlot AMS{self.ams_id} Slot{self.slot_number}>"

    @property
    def full_entity_name(self):
        """Construire le nom complet de l'entité HA"""
        if not self.ha_entity_name:
            return None
        return self.ha_entity_name

    @property
    def weight_percentage(self):
        """Pourcentage de filament restant par rapport au poids initial"""
        if not self.spool or not self.last_sync_weight:
            return None
        if self.spool.initial_weight <= 0:
            return 0
        return (self.last_sync_weight / self.spool.initial_weight) * 100

    @property
    def status_color(self):
        """Couleur d'état basée sur le pourcentage"""
        percentage = self.weight_percentage
        if not percentage:
            return "gray"  # Vide ou pas de données
        if percentage > 50:
            return "green"
        elif percentage > 25:
            return "yellow"
        else:
            return "red"

    def to_dict(self):
        """Convertir en dictionnaire pour l'API"""
        return {
            "id": self.id,
            "ams_id": self.ams_id,
            "slot_number": self.slot_number,
            "spool_id": self.spool_id,
            "spool_name": (
                f"{self.spool.brand.name} - {self.spool.color.name}"
                if self.spool
                else None
            ),
            "loaded_at": self.loaded_at.isoformat() if self.loaded_at else None,
            "ha_entity_name": self.ha_entity_name,
            "last_sync_weight": self.last_sync_weight,
            "last_sync_at": self.last_sync_at.isoformat()
            if self.last_sync_at
            else None,
            "weight_percentage": self.weight_percentage,
            "status_color": self.status_color,
            "is_active": self.is_active,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
