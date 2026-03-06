"""
Endpoints REST pour l'identification de speakers
"""
from flask import Blueprint, request, jsonify
import os
import uuid

from services import IdentificationService
from utils import validate_audio_file, validate_confidence_threshold
from utils.exceptions import APIException
from config import Config

identifications_bp = Blueprint('identifications', __name__)
identification_service = IdentificationService()


@identifications_bp.route('', methods=['POST'])
def identify_speaker():
    """
    POST /api/v1/identifications
    Identifie un speaker depuis un fichier audio
    
    Form Data:
        - audio_file: Fichier audio à identifier (required)
        - threshold: Seuil de confiance 0.0-1.0 (optional, default: 0.55)
    
    Returns:
        200: Résultat d'identification
        400: Données invalides
        404: Aucun speaker enregistré
    """
    print("\n[DEBUG] 🔍 === IDENTIFY SPEAKER REQUEST ===")
    
    # Get audio file
    if 'audio_file' not in request.files:
        print("[DEBUG] ❌ No audio file in request")
        raise APIException("No audio file provided", 400)
    
    file = request.files['audio_file']
    print(f"[DEBUG] 📄 Audio file received:")
    print(f"[DEBUG]    - Filename: {file.filename}")
    print(f"[DEBUG]    - Content-Type: {file.content_type}")
    print(f"[DEBUG]    - Size: {file.content_length if file.content_length else 'unknown'}")
    
    validate_audio_file(file)
    
    # Get threshold (optional)
    threshold_str = request.form.get('threshold')
    threshold = None
    if threshold_str:
        try:
            threshold = validate_confidence_threshold(float(threshold_str))
            print(f"[DEBUG] 🎯 Threshold: {threshold}")
        except ValueError:
            raise APIException("Invalid threshold value", 400)
    else:
        print(f"[DEBUG] 🎯 Using default threshold")
    
    # Save file to temp folder (non supprimé)
    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else 'webm'
    filename = f"{uuid.uuid4()}.{ext}"
    temp_path = os.path.join(Config.TEMP_FOLDER, filename)
    
    print(f"[DEBUG] 💾 Saving file to: {temp_path}")
    file.save(temp_path)
    
    if os.path.exists(temp_path):
        file_size = os.path.getsize(temp_path)
        print(f"[DEBUG] ✅ File saved successfully: {file_size} bytes ({file_size / 1024:.2f} KB)")
    else:
        print(f"[DEBUG] ❌ File NOT saved: {temp_path}")
    
    # Identify speaker
    print(f"[DEBUG] 🚀 Calling identification_service.identify_from_audio()")
    result = identification_service.identify_from_audio(temp_path, threshold)
    
    print(f"[DEBUG] ✅ Identification result: {result.speaker_name} (confidence: {result.confidence:.4f})")
    print("[DEBUG] === END IDENTIFY SPEAKER ===\n")
    
    return jsonify({
        'success': True,
        'identification': result.to_dict()
    }), 200


@identifications_bp.route('/verify/<speaker_id>', methods=['POST'])
def verify_speaker(speaker_id):
    """
    POST /api/v1/identifications/verify/{speaker_id}
    Vérifie si l'audio correspond à un speaker spécifique
    
    Form Data:
        - audio_file: Fichier audio à vérifier (required)
        - threshold: Seuil de confiance (optional, default: 0.55)
    
    Returns:
        200: Résultat de vérification
        400: Données invalides
        404: Speaker non trouvé
    """
    # Get audio file
    if 'audio_file' not in request.files:
        raise APIException("No audio file provided", 400)
    
    file = request.files['audio_file']
    validate_audio_file(file)
    
    # Get threshold (optional)
    threshold_str = request.form.get('threshold')
    threshold = None
    if threshold_str:
        try:
            threshold = validate_confidence_threshold(float(threshold_str))
        except ValueError:
            raise APIException("Invalid threshold value", 400)
    
    # Save file to temp folder (non supprimé)
    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else 'webm'
    filename = f"{uuid.uuid4()}.{ext}"
    temp_path = os.path.join(Config.TEMP_FOLDER, filename)
    file.save(temp_path)
    
    # Verify speaker
    result = identification_service.verify_speaker(temp_path, speaker_id, threshold)
    
    return jsonify({
        'success': True,
        'verification': result.to_dict()
    }), 200
