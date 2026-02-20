"""
Factory Flask pour FilamentStock
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from config import config

# Extensions
db = SQLAlchemy()
migrate = Migrate()


def create_app(config_name="default"):
    """Factory Flask pour créer l'application"""

    app = Flask(__name__)

    # Charger configuration
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)

    # Initialiser extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Initialiser les services
    from app.services.ollama_service import ollama_service
    from app.services.qrcode_service import qrcode_service
    from app.services.homeassistant_service import homeassistant_service

    ollama_service.init_app(app)
    qrcode_service.init_app(app)
    homeassistant_service.init_app(app)

    # Initialiser le scheduler (doit être fait après les services)
    from app.scheduler import init_scheduler

    init_scheduler(app)

    # Importer et enregistrer les modèles (pour Flask-Migrate)
    with app.app_context():
        from app.models import (
            Brand,
            FilamentType,
            Color,
            Spool,
            UsageHistory,
            VisionFeedback,
            Printer,
            AMS,
            AMSSlot,
            AMSHistory,
        )

    # Enregistrer blueprints
    from app.routes import web_bp, api_bp, vision_bp
    from app.routes.ams import ams_bp

    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(vision_bp)
    app.register_blueprint(ams_bp)

    # Context processors (variables globales templates)
    @app.context_processor
    def inject_globals():
        """Injecter des variables globales dans tous les templates"""
        try:
            from app.models import Spool

            low_stock_count = Spool.query.filter(
                Spool.current_weight < Spool.low_stock_threshold
            ).count()
        except:
            low_stock_count = 0

        return {"low_stock_count": low_stock_count}

    # Filtres Jinja personnalisés
    @app.template_filter("text_color_for_bg")
    def text_color_for_bg(hex_color):
        """Détermine si le texte doit être blanc ou noir selon la luminosité du fond

        Utilise la formule de luminosité relative: L = 0.299*R + 0.587*G + 0.114*B
        Si L > 128, la couleur est claire -> texte noir
        Sinon, la couleur est sombre -> texte blanc
        """
        # Retirer le # si présent
        hex_color = hex_color.lstrip("#")

        # Convertir en RGB
        try:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)

            # Calculer la luminosité
            luminosity = 0.299 * r + 0.587 * g + 0.114 * b

            # Retourner noir si clair, blanc si sombre
            return "black" if luminosity > 128 else "white"
        except:
            return "black"  # Par défaut

    return app
