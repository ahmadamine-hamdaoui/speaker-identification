"""
Export des blueprints API v1
"""
from .speakers import speakers_bp
from .identifications import identifications_bp
from .health import health_bp

__all__ = ['speakers_bp', 'identifications_bp', 'health_bp']
