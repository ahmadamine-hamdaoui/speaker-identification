"""
Exceptions personnalisées pour l'API REST
"""

class APIException(Exception):
    """Exception de base pour l'API"""
    status_code = 500
    
    def __init__(self, message, status_code=None, payload=None):
        super().__init__()
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.payload = payload
    
    def to_dict(self):
        rv = dict(self.payload or ())
        rv['error'] = self.message
        rv['success'] = False
        return rv


class ValidationError(APIException):
    """Erreur de validation des données"""
    status_code = 400


class SpeakerNotFoundError(APIException):
    """Speaker introuvable"""
    status_code = 404


class SpeakerAlreadyExistsError(APIException):
    """Speaker existe déjà"""
    status_code = 409


class AudioProcessingError(APIException):
    """Erreur lors du traitement audio"""
    status_code = 500


class InsufficientSamplesError(ValidationError):
    """Pas assez d'échantillons audio"""
    pass


class InvalidAudioFormatError(ValidationError):
    """Format audio invalide"""
    pass


class NoSpeakersEnrolledError(APIException):
    """Aucun speaker enregistré"""
    status_code = 404
