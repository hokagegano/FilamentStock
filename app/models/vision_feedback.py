"""
Modèle VisionFeedback (Feedback pour le scanner IA)
"""

from datetime import datetime
from app import db


class VisionFeedback(db.Model):
    """Feedback des analyses du scanner IA"""

    __tablename__ = "vision_feedback"

    id = db.Column(db.Integer, primary_key=True)
    spool_id = db.Column(
        db.Integer, db.ForeignKey("spools.id"), nullable=True, index=True
    )

    # Données de l'analyse
    image_path = db.Column(db.String(255), nullable=False)
    raw_response = db.Column(db.Text, nullable=True)  # Réponse brute Ollama
    extracted_data = db.Column(db.JSON, nullable=True)  # Données extraites
    user_corrections = db.Column(db.JSON, nullable=True)  # Corrections utilisateur
    confidence_score = db.Column(db.String(20), nullable=True)  # low, medium, high

    # Feedback utilisateur
    was_helpful = db.Column(db.Boolean, nullable=True)
    feedback_notes = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f"<VisionFeedback {self.confidence_score} helpful={self.was_helpful}>"

    def to_dict(self):
        """Convertir en dictionnaire pour API"""
        return {
            "id": self.id,
            "spool_id": self.spool_id,
            "image_path": self.image_path,
            "extracted_data": self.extracted_data,
            "user_corrections": self.user_corrections,
            "confidence_score": self.confidence_score,
            "was_helpful": self.was_helpful,
            "feedback_notes": self.feedback_notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
