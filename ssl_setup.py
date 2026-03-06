#!/usr/bin/env python3
"""
Script de configuration SSL/TLS pour Voxymore
Génère les certificats auto-signés nécessaires pour HTTPS
"""
import os
import subprocess
import sys
from pathlib import Path

def generate_self_signed_certificate():
    """Générer un certificat auto-signé avec OpenSSL"""
    
    from config import Config
    
    # Créer le répertoire ssl s'il n'existe pas
    os.makedirs(Config.SSL_DIR, exist_ok=True)
    
    cert_path = Config.SSL_CERT_PATH
    key_path = Config.SSL_KEY_PATH
    
    print("=" * 70)
    print("🔐 Génération des certificats SSL auto-signés")
    print("=" * 70)
    
    # Vérifier si les certificats existent déjà
    if os.path.exists(cert_path) and os.path.exists(key_path):
        print(f"\n✅ Les certificats existent déjà :")
        print(f"   Certificat: {cert_path}")
        print(f"   Clé privée: {key_path}")
        response = input("\n🔄 Voulez-vous les régénérer ? (y/n) : ").strip().lower()
        if response != 'y':
            print("❌ Opération annulée")
            return False
    
    print(f"\n📁 Répertoire SSL: {Config.SSL_DIR}")
    print(f"📄 Certificat: {cert_path}")
    print(f"🔑 Clé privée: {key_path}")
    
    try:
        # Commande OpenSSL pour générer un certificat auto-signé valide 365 jours
        cmd = [
            'openssl', 'req', '-x509',
            '-newkey', 'rsa:2048',
            '-keyout', key_path,
            '-out', cert_path,
            '-days', '365',
            '-nodes',  # Sans passphrase
            '-subj', '/C=FR/ST=France/L=Paris/O=Voxymore/CN=voxymore.local'
        ]
        
        print("\n⏳ Génération en cours...")
        print(f"   Commande: {' '.join(cmd)}\n")
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        
        if result.returncode == 0:
            print("✅ Certificats générés avec succès !")
            print(f"\n📊 Informations du certificat :")
            print("-" * 70)
            
            # Afficher les informations du certificat
            info_cmd = ['openssl', 'x509', '-in', cert_path, '-text', '-noout']
            info_result = subprocess.run(info_cmd, capture_output=True, text=True)
            
            # Afficher seulement les lignes importantes
            for line in info_result.stdout.split('\n'):
                if any(keyword in line for keyword in ['Subject:', 'Issuer:', 'Not Before:', 'Not After:', 'Public-Key:']):
                    print(f"   {line.strip()}")
            
            print("-" * 70)
            print("\n✨ Configuration SSL terminée !")
            print("\n📝 Notes importantes :")
            print("   • Certificat auto-signé (non reconnu par les navigateurs)")
            print("   • À utiliser uniquement en développement/test")
            print("   • Pour la production, utilisez Let's Encrypt ou autre CA")
            print("\n🚀 Vous pouvez maintenant démarrer le serveur en mode HTTPS")
            print("   Modifiez config.py et définissez USE_SSL=True\n")
            
            return True
        else:
            print(f"❌ Erreur lors de la génération des certificats:")
            print(f"   {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("\n❌ ERREUR: OpenSSL n'est pas installé !")
        print("\n📦 Installation :")
        print("   Linux (Ubuntu/Debian): sudo apt-get install openssl")
        print("   Linux (CentOS/RHEL): sudo yum install openssl")
        print("   macOS: brew install openssl")
        print("   Windows: https://slproweb.com/products/Win32OpenSSL.html")
        print("\nOu utilisez Python pour générer les certificats...")
        generate_with_cryptography()
        return True
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
        return False

def generate_with_cryptography():
    """Générer les certificats avec la librairie cryptography (fallback)"""
    try:
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.backends import default_backend
        from cryptography.hazmat.primitives.asymmetric import rsa
        import datetime
        
        from config import Config
        
        print("\n⏳ Utilisation de la méthode cryptography...")
        
        # Générer la clé privée
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        
        # Créer le certificat
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, u"FR"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, u"France"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, u"Paris"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, u"Voxymore"),
            x509.NameAttribute(NameOID.COMMON_NAME, u"voxymore.local"),
        ])
        
        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            private_key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.datetime.utcnow()
        ).not_valid_after(
            datetime.datetime.utcnow() + datetime.timedelta(days=365)
        ).add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName(u"localhost"),
                x509.DNSName(u"voxymore.local"),
                x509.DNSName(u"*.voxymore.local"),
            ]),
            critical=False,
        ).sign(private_key, hashes.SHA256(), default_backend())
        
        # Écrire les fichiers
        with open(Config.SSL_KEY_PATH, "wb") as f:
            f.write(private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption()
            ))
        
        with open(Config.SSL_CERT_PATH, "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
        
        print("✅ Certificats générés avec succès (méthode cryptography) !")
        print(f"   Certificat: {Config.SSL_CERT_PATH}")
        print(f"   Clé privée: {Config.SSL_KEY_PATH}\n")
        return True
        
    except ImportError:
        print("❌ La librairie cryptography n'est pas installée")
        print("   Installez-la avec: pip install cryptography")
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

if __name__ == '__main__':
    print("\n")
    
    if not generate_self_signed_certificate():
        # Fallback sur cryptography si OpenSSL n'est pas disponible
        if not generate_with_cryptography():
            sys.exit(1)
    
    sys.exit(0)
