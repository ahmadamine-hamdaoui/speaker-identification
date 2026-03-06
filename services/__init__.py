"""
Export des services
"""
from .embedding_service import EmbeddingService
from .speaker_service import SpeakerService
from .identification_service import IdentificationService

__all__ = ['EmbeddingService', 'SpeakerService', 'IdentificationService']
