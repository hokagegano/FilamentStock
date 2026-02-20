"""
Modèle Spool (Bobine de filament en stock)
"""

from datetime import datetime
from app import db


class Spool(db.Model):
    """Bobine de filament en stock"""

    __tablename__ = "spools"

    id = db.Column(db.Integer, primary_key=True)

    # Relations FK
    brand_id = db.Column(
        db.Integer, db.ForeignKey("brands.id"), nullable=False, index=True
    )
    filament_type_id = db.Column(
        db.Integer, db.ForeignKey("filament_types.id"), nullable=False, index=True
    )
    color_id = db.Column(
        db.Integer, db.ForeignKey("colors.id"), nullable=False, index=True
    )

    # Caractéristiques
    diameter = db.Column(db.Float, nullable=False)  # 1.75 ou 2.85
    initial_weight = db.Column(db.Float, nullable=False)  # grammes
    current_weight = db.Column(db.Float, nullable=False, index=True)  # grammes

    # Achat
    purchase_date = db.Column(db.Date, nullable=False)
    purchase_price = db.Column(db.Float, nullable=True)  # euros
    supplier = db.Column(db.String(100), nullable=True)

    # Stockage
    storage_location = db.Column(db.String(100), nullable=True)
    notes = db.Column(db.Text, nullable=True)

    # Fichiers
    qr_code_path = db.Column(db.String(255), nullable=True)
    label_image_path = db.Column(db.String(255), nullable=True)  # Photo debug

    # Alertes
    low_stock_threshold = db.Column(db.Float, default=100.0)  # grammes

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relations
    usage_history = db.relationship(
        "UsageHistory",
        backref="spool",
        lazy="dynamic",
        cascade="all, delete-orphan",
        order_by="UsageHistory.usage_date.desc()",
    )
    vision_feedbacks = db.relationship(
        "VisionFeedback", backref="spool", lazy="dynamic"
    )
    ams_slot = db.relationship(
        "AMSSlot", back_populates="spool", uselist=False
    )  # One-to-one
    ams_history_entries = db.relationship(
        "AMSHistory", back_populates="spool", lazy="dynamic"
    )

    def __repr__(self):
        return f"<Spool {self.brand.name} {self.filament_type.name} {self.color.name}>"

    @property
    def is_low_stock(self):
        """Vérifie si le stock est bas"""
        return self.current_weight < self.low_stock_threshold

    @property
    def usage_percentage(self):
        """Pourcentage utilisé"""
        if self.initial_weight <= 0:
            return 0
        used = self.initial_weight - self.current_weight
        return round((used / self.initial_weight) * 100, 1)

    @property
    def is_loaded_in_ams(self):
        """Vérifie si la bobine est chargée dans un AMS"""
        return self.ams_slot is not None and self.ams_slot.is_active

    @property
    def ams_location(self):
        """Retourne l'emplacement AMS si chargé"""
        if not self.is_loaded_in_ams:
            return None
        slot = self.ams_slot
        return {
            "printer": slot.ams.printer.name,
            "ams_number": slot.ams.ams_number,
            "slot_number": slot.slot_number,
        }

    def to_dict(self):
        """Convertir en dictionnaire pour API"""
        return {
            "id": self.id,
            "brand": self.brand.to_dict(),
            "filament_type": self.filament_type.to_dict(),
            "color": self.color.to_dict(),
            "diameter": self.diameter,
            "initial_weight": self.initial_weight,
            "current_weight": self.current_weight,
            "purchase_date": self.purchase_date.isoformat()
            if self.purchase_date
            else None,
            "purchase_price": self.purchase_price,
            "supplier": self.supplier,
            "storage_location": self.storage_location,
            "notes": self.notes,
            "qr_code_path": self.qr_code_path,
            "low_stock_threshold": self.low_stock_threshold,
            "is_low_stock": self.is_low_stock,
            "usage_percentage": self.usage_percentage,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
