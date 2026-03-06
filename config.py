"""
Configuration centralisée pour l'API REST de reconnaissance vocale
"""
import os

class Config:
    """Configuration de base"""
    
    # Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    TEMP_FOLDER = os.path.join(BASE_DIR, 'temp')  # Dossier pour les fichiers temporaires (non supprimés)
    SSL_DIR = os.path.join(BASE_DIR, 'ssl')  # Dossier pour les certificats SSL
    
    # Déterminer le chemin ffmpeg selon le système d'exploitation
    import platform
    if platform.system() == 'Windows':
        FFMPEG_PATH = os.path.join(BASE_DIR, 'ffmpeg', 'ffmpeg-8.0.1-essentials_build', 'bin', 'ffmpeg.exe')
    else:
        FFMPEG_PATH = 'ffmpeg'  # Sur Linux, utiliser la version système
    
    # SSL Certificates (pour HTTPS)
    SSL_CERT_PATH = os.path.join(SSL_DIR, 'cert.pem')
    SSL_KEY_PATH = os.path.join(SSL_DIR, 'key.pem')
    
    # Database
    SPEAKER_PROFILES_PATH = os.path.join(DATA_DIR, 'speaker_profiles.pkl')
    
    # API Settings
    API_VERSION = 'v1'
    API_PREFIX = f'/api/{API_VERSION}'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # Audio Settings
    ALLOWED_AUDIO_EXTENSIONS = {'wav', 'webm', 'ogg', 'mp3', 'flac'}
    SAMPLE_RATE = 16000
    MIN_AUDIO_DURATION = 0.5  # secondes
    MAX_AUDIO_DURATION = 30    # secondes
    
    # Speaker Recognition Settings
    MIN_ENROLLMENT_SAMPLES = 3
    MAX_ENROLLMENT_SAMPLES = 10
    DEFAULT_CONFIDENCE_THRESHOLD = 0.55
    EMBEDDING_DIM = 256
    
    # WeSpeaker Settings
    WESPEAKER_LANG = 'en'  # 'en' pour VoxCeleb, 'chs' pour CNCeleb
    
    # CORS Settings (si besoin d'accès externe)
    CORS_ORIGINS = [
        'http://localhost:3000', 
        'http://localhost:5000',
        'https://localhost:5000',
        'https://*:5000'  # Autoriser HTTPS depuis n'importe quelle IP sur le port 5000
    ]
    
    @staticmethod
    def init_app():
        """Initialize application directories"""
        os.makedirs(Config.DATA_DIR, exist_ok=True)
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(Config.TEMP_FOLDER, exist_ok=True)  # Créer le dossier temp
        os.makedirs(Config.SSL_DIR, exist_ok=True)


class DevelopmentConfig(Config):
    """Configuration pour le développement"""
    DEBUG = True
    TESTING = False
    USE_SSL = True  # HTTPS activé pour l'accès réseau (microphone)


class ProductionConfig(Config):
    """Configuration pour la production"""
    DEBUG = False
    TESTING = False
    USE_SSL = True  # HTTPS en production


class TestingConfig(Config):
    """Configuration pour les tests"""
    DEBUG = True
    TESTING = True
    USE_SSL = False
    SPEAKER_PROFILES_PATH = os.path.join(Config.DATA_DIR, 'test_speaker_profiles.pkl')


# Configuration par défaut
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
