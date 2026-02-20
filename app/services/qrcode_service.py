"""
Service pour la génération de QR codes pour les bobines
"""

import qrcode
from pathlib import Path
from flask import current_app, url_for
import os


class QRCodeService:
    """Service pour générer et gérer les QR codes"""

    def __init__(self):
        self.qrcode_dir = None

    def init_app(self, app):
        """Initialiser le service avec la configuration Flask"""
        static_folder = app.config.get("STATIC_FOLDER", "app/static")
        self.qrcode_dir = Path(static_folder) / "qrcodes"

        # Créer le répertoire s'il n'existe pas
        self.qrcode_dir.mkdir(parents=True, exist_ok=True)

    def generate_qrcode_for_spool(self, spool_id: int) -> str:
        """
        Générer un QR code pour une bobine

        Args:
            spool_id: ID de la bobine

        Returns:
            Chemin relatif du fichier QR code généré
        """
        try:
            # Générer l'URL de détail de la bobine
            # Note: on génère l'URL complète avec le domaine pour que le QR code fonctionne partout
            detail_url = f"{current_app.config.get('BASE_URL', 'http://192.168.3.88:5000')}/spools/{spool_id}"

            # Créer le QR code
            qr = qrcode.QRCode(
                version=1,  # Taille du QR (1 = le plus petit)
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(detail_url)
            qr.make(fit=True)

            # Créer l'image
            img = qr.make_image(fill_color="black", back_color="white")

            # Sauvegarder l'image
            filename = f"spool_{spool_id}.png"
            filepath = self.qrcode_dir / filename
            img.save(str(filepath))

            # Retourner le chemin relatif pour l'affichage web
            return f"qrcodes/{filename}"

        except Exception as e:
            current_app.logger.error(f"Erreur lors de la génération du QR code: {e}")
            return None

    def delete_qrcode_for_spool(self, spool_id: int) -> bool:
        """
        Supprimer le QR code d'une bobine

        Args:
            spool_id: ID de la bobine

        Returns:
            True si supprimé avec succès, False sinon
        """
        try:
            filename = f"spool_{spool_id}.png"
            filepath = self.qrcode_dir / filename

            if filepath.exists():
                filepath.unlink()
                return True
            return False

        except Exception as e:
            current_app.logger.error(f"Erreur lors de la suppression du QR code: {e}")
            return False

    def qrcode_exists(self, spool_id: int) -> bool:
        """
        Vérifier si un QR code existe pour une bobine

        Args:
            spool_id: ID de la bobine

        Returns:
            True si le QR code existe, False sinon
        """
        filename = f"spool_{spool_id}.png"
        filepath = self.qrcode_dir / filename
        return filepath.exists()


# Instance globale du service
qrcode_service = QRCodeService()
