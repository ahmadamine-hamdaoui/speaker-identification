"""
Point d'entrée principal de l'API REST
Application Flask avec architecture REST complète
"""
from api import create_app
from config import Config, DevelopmentConfig
import os
import sys

# Créer l'application Flask
app = create_app('development')

def check_ssl_certificates():
    """Vérifier si les certificats SSL existent, sinon afficher un message"""
    cert_exists = os.path.exists(Config.SSL_CERT_PATH)
    key_exists = os.path.exists(Config.SSL_KEY_PATH)
    
    if not cert_exists or not key_exists:
        print("\n⚠️  CERTIFICATS SSL MANQUANTS")
        print("=" * 70)
        print("Pour utiliser HTTPS en production, générez les certificats avec :")
        print(f"\n  python ssl_setup.py\n")
        print("=" * 70)
        return False
    return True

if __name__ == '__main__':
    # Initialiser les répertoires
    Config.init_app()
    
    print("=" * 70)
    print("🎤 Speaker Identification REST API")
    print("=" * 70)
    
    # Vérifier les certificats SSL
    ssl_available = check_ssl_certificates()
    
    # Déterminer le mode HTTP/HTTPS - Utiliser DevelopmentConfig au lieu de Config
    use_ssl = getattr(DevelopmentConfig, 'USE_SSL', False) and ssl_available
    protocol = 'https' if use_ssl else 'http'
    port = 5000
    
    print(f"📍 Server: {protocol}://localhost:{port}")
    print(f"📍 API Base: {protocol}://localhost:{port}{Config.API_PREFIX}")
    print(f"📍 Health Check: {protocol}://localhost:{port}{Config.API_PREFIX}/health")
    print("=" * 70)
    print(f"📁 Upload Folder: {Config.UPLOAD_FOLDER}")
    print(f"📁 Data Folder: {Config.DATA_DIR}")
    print(f"📁 Profiles DB: {Config.SPEAKER_PROFILES_PATH}")
    print("=" * 70)
    print("\n🚀 Starting server...\n")
    
    # Préparer les paramètres SSL
    ssl_context = None
    if use_ssl:
        ssl_context = (Config.SSL_CERT_PATH, Config.SSL_KEY_PATH)
        print(f"🔒 Mode HTTPS activé")
        print(f"   Certificat: {Config.SSL_CERT_PATH}")
        print(f"   Clé privée: {Config.SSL_KEY_PATH}\n")
    else:
        print(f"ℹ️  Mode HTTP (pas de SSL)\n")
    
    app.run(
        debug=True,
        host='0.0.0.0',
        port=port,
        ssl_context=ssl_context
    )
