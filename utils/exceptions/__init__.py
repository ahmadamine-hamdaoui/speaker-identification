"""
Export des exceptions personnalisées
"""
from .custom_errors import (
    APIException,
    ValidationError,
    SpeakerNotFoundError,
    SpeakerAlreadyExistsError,
    AudioProcessingError,
    InsufficientSamplesError,
    InvalidAudioFormatError,
    NoSpeakersEnrolledError
)

__all__ = [
    'APIException',
    'ValidationError',
    'SpeakerNotFoundError',
    'SpeakerAlreadyExistsError',
    'AudioProcessingError',
    'InsufficientSamplesError',
    'InvalidAudioFormatError',
    'NoSpeakersEnrolledError'
]
