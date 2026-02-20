"""
Configuration FilamentStock
"""

import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Configuration de base"""

    # Secret key pour sessions
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key-change-in-production"

    # Base de données SQLite
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL"
    ) or "sqlite:///" + os.path.join(basedir, "instance", "filamentstock.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Configuration Ollama Vision
    OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL") or "http://192.168.3.93:11434"
    OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL") or "qwen3-vl:2b"
    OLLAMA_TIMEOUT = int(os.environ.get("OLLAMA_TIMEOUT", 45))  # secondes

    # Configuration Home Assistant
    HA_BASE_URL = os.environ.get("HA_BASE_URL")  # Ex: http://homeassistant.local:8123
    HA_TOKEN = os.environ.get("HA_TOKEN")  # Long-Lived Access Token
    HA_TIMEOUT = int(os.environ.get("HA_TIMEOUT", 10))  # secondes

    # Configuration Synchronisation AMS
    AMS_SYNC_ENABLED = os.environ.get("AMS_SYNC_ENABLED", "true").lower() == "true"
    AMS_SYNC_INTERVAL = int(
        os.environ.get("AMS_SYNC_INTERVAL", 600)
    )  # 10 minutes par défaut
    AMS_WEIGHT_TOLERANCE = float(os.environ.get("AMS_WEIGHT_TOLERANCE", 5))  # grammes

    # Upload & Fichiers
    UPLOAD_FOLDER = os.path.join(basedir, "app", "static", "uploads")
    QR_CODE_FOLDER = os.path.join(basedir, "app", "static", "qrcodes")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB max
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

    # Vision AI
    VISION_MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10MB
    VISION_STORE_DEBUG_IMAGES = True  # Stocker photos pour debug

    # Pagination
    ITEMS_PER_PAGE = 12

    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(days=30)

    @staticmethod
    def init_app(app):
        """Initialisation de l'application"""
        # Créer les dossiers nécessaires
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(Config.QR_CODE_FOLDER, exist_ok=True)
        os.makedirs(os.path.join(basedir, "instance"), exist_ok=True)


class DevelopmentConfig(Config):
    """Configuration développement"""

    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    """Configuration tests"""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(Config):
    """Configuration production"""

    DEBUG = False
    TESTING = False

    @classmethod
    def init_app(cls, app):
        Config.init_app(app)

        # Logging
        import logging
        from logging.handlers import RotatingFileHandler

        if not os.path.exists("logs"):
            os.mkdir("logs")

        file_handler = RotatingFileHandler(
            "logs/filamentstock.log", maxBytes=10240000, backupCount=10
        )
        file_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]"
            )
        )
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

        app.logger.setLevel(logging.INFO)
        app.logger.info("FilamentStock startup")


# Configuration dictionary
config = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
