"""
Blueprints routes FilamentStock
"""

from app.routes.web import bp as web_bp
from app.routes.api import bp as api_bp
from app.routes.vision import bp as vision_bp

__all__ = ["web_bp", "api_bp", "vision_bp"]
