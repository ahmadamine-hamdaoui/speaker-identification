"""
Endpoints REST pour la gestion des speakers
"""
from flask import Blueprint, request, jsonify
import os
import uuid
from werkzeug.utils import secure_filename

from services import SpeakerService
from utils import validate_audio_files
from utils.exceptions import APIException
from config import Config

speakers_bp = Blueprint('speakers', __name__)
speaker_service = SpeakerService()


@speakers_bp.route('', methods=['GET'])
def get_all_speakers():
    """
    GET /api/v1/speakers
    Récupère la liste de tous les speakers enregistrés
    
    Returns:
        200: Liste des speakers
    """
    speakers = speaker_service.get_all_speakers()
    return jsonify({
        'success': True,
        'count': len(speakers),
        'speakers': [s.to_dict() for s in speakers]
    }), 200


@speakers_bp.route('/<speaker_id>', methods=['GET'])
def get_speaker(speaker_id):
    """
    GET /api/v1/speakers/{speaker_id}
    Récupère les détails d'un speaker spécifique
    
    Returns:
        200: Détails du speaker
        404: Speaker non trouvé
    """
    speaker = speaker_service.get_speaker_by_id(speaker_id)
    return jsonify({
        'success': True,
        'speaker': speaker.to_dict()
    }), 200


@speakers_bp.route('', methods=['POST'])
def create_speaker():
    """
    POST /api/v1/speakers
    Crée un nouveau speaker avec enrôlement vocal
    
    Form Data:
        - name: Nom du speaker (required)
        - audio_files: Fichiers audio d'entraînement (min 3, required)
    
    Returns:
        201: Speaker créé avec succès
        400: Données invalides
    """
    print("\n[DEBUG] 📥 === CREATE SPEAKER REQUEST ===")
    
    # Get speaker name
    speaker_name = request.form.get('name', '').strip()
    print(f"[DEBUG] 👤 Speaker name: {speaker_name}")
    
    if not speaker_name:
        raise APIException("Speaker name is required", 400)
    
    # Get audio files
    if 'audio_files' not in request.files:
        print("[DEBUG] ❌ No audio files in request")
        raise APIException("No audio files provided", 400)
    
    files = request.files.getlist('audio_files')
    print(f"[DEBUG] 📁 Received {len(files)} files")
    
    for idx, file in enumerate(files):
        print(f"[DEBUG] 📄 File {idx + 1}:")
        print(f"[DEBUG]    - Filename: {file.filename}")
        print(f"[DEBUG]    - Content-Type: {file.content_type}")
        print(f"[DEBUG]    - Size: {file.content_length if file.content_length else 'unknown'}")
    
    validate_audio_files(files, min_count=Config.MIN_ENROLLMENT_SAMPLES)
    
    # Save uploaded files to temp folder (non supprimés)
    temp_files = []
    for idx, file in enumerate(files):
        if file and file.filename:
            # Generate secure filename
            ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else 'webm'
            filename = f"{uuid.uuid4()}.{ext}"
            filepath = os.path.join(Config.TEMP_FOLDER, filename)
            
            print(f"[DEBUG] 💾 Saving file {idx + 1} to: {filepath}")
            
            # Save and flush the file to ensure it's completely written
            file.save(filepath)
            file.stream.close()  # Close the stream to ensure all data is written
            
            # Vérifier que le fichier a été sauvegardé
            if os.path.exists(filepath):
                file_size = os.path.getsize(filepath)
                print(f"[DEBUG] ✅ File saved successfully: {file_size} bytes ({file_size / 1024:.2f} KB)")
                
                # Verify file is not empty or corrupted
                if file_size == 0:
                    print(f"[DEBUG] ⚠️ Warning: File is empty!")
                    os.remove(filepath)
                    raise APIException(f"Uploaded file {file.filename} is empty", 400)
                elif file_size < 100:  # WebM files should be at least 100 bytes
                    print(f"[DEBUG] ⚠️ Warning: File is too small (possibly corrupted)!")
                    os.remove(filepath)
                    raise APIException(f"Uploaded file {file.filename} appears to be corrupted (too small)", 400)
            else:
                print(f"[DEBUG] ❌ File NOT saved: {filepath}")
                raise APIException(f"Failed to save file {file.filename}", 500)
            
            temp_files.append(filepath)
    
    print(f"[DEBUG] 📦 Total temp files saved: {len(temp_files)}")
    
    # Create speaker
    print(f"[DEBUG] 🚀 Calling speaker_service.create_speaker()")
    speaker = speaker_service.create_speaker(speaker_name, temp_files)
    
    print(f"[DEBUG] ✅ Speaker created: {speaker.id}")
    print("[DEBUG] === END CREATE SPEAKER ===\n")
    
    return jsonify({
        'success': True,
        'message': f"Speaker '{speaker.name}' enrolled successfully",
        'speaker': speaker.to_dict()
    }), 201


@speakers_bp.route('/<speaker_id>', methods=['PUT'])
def update_speaker(speaker_id):
    """
    PUT /api/v1/speakers/{speaker_id}
    Met à jour un speaker avec de nouveaux échantillons audio
    
    Form Data:
        - audio_files: Nouveaux fichiers audio (required)
    
    Returns:
        200: Speaker mis à jour
        404: Speaker non trouvé
    """
    print("\n[DEBUG] 📥 === UPDATE SPEAKER REQUEST ===")
    print(f"[DEBUG] 🔑 Speaker ID: {speaker_id}")
    
    # Get audio files
    if 'audio_files' not in request.files:
        print("[DEBUG] ❌ No audio files in request")
        raise APIException("No audio files provided", 400)
    
    files = request.files.getlist('audio_files')
    print(f"[DEBUG] 📁 Received {len(files)} new files")
    
    for idx, file in enumerate(files):
        print(f"[DEBUG] 📄 File {idx + 1}:")
        print(f"[DEBUG]    - Filename: {file.filename}")
        print(f"[DEBUG]    - Content-Type: {file.content_type}")
    
    validate_audio_files(files, min_count=1)
    
    # Save uploaded files to temp folder (non supprimés)
    temp_files = []
    for idx, file in enumerate(files):
        if file and file.filename:
            ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else 'webm'
            filename = f"{uuid.uuid4()}.{ext}"
            filepath = os.path.join(Config.TEMP_FOLDER, filename)
            
            print(f"[DEBUG] 💾 Saving file {idx + 1} to: {filepath}")
            
            # Save and flush the file to ensure it's completely written
            file.save(filepath)
            file.stream.close()  # Close the stream to ensure all data is written
            
            if os.path.exists(filepath):
                file_size = os.path.getsize(filepath)
                print(f"[DEBUG] ✅ File saved: {file_size} bytes ({file_size / 1024:.2f} KB)")
                
                # Verify file is not empty or corrupted
                if file_size == 0:
                    print(f"[DEBUG] ⚠️ Warning: File is empty!")
                    os.remove(filepath)
                    raise APIException(f"Uploaded file {file.filename} is empty", 400)
                elif file_size < 100:
                    print(f"[DEBUG] ⚠️ Warning: File is too small (possibly corrupted)!")
                    os.remove(filepath)
                    raise APIException(f"Uploaded file {file.filename} appears to be corrupted (too small)", 400)
            else:
                print(f"[DEBUG] ❌ File NOT saved: {filepath}")
                raise APIException(f"Failed to save file {file.filename}", 500)
            
            temp_files.append(filepath)
    
    print(f"[DEBUG] 📦 Total temp files saved: {len(temp_files)}")
    
    # Update speaker
    print(f"[DEBUG] 🚀 Calling speaker_service.update_speaker()")
    speaker = speaker_service.update_speaker(speaker_id, temp_files)
    
    print(f"[DEBUG] ✅ Speaker updated: {speaker.id}")
    print("[DEBUG] === END UPDATE SPEAKER ===\n")
    
    return jsonify({
        'success': True,
        'message': f"Speaker '{speaker.name}' updated successfully",
        'speaker': speaker.to_dict()
    }), 200


@speakers_bp.route('/<speaker_id>', methods=['DELETE'])
def delete_speaker(speaker_id):
    """
    DELETE /api/v1/speakers/{speaker_id}
    Supprime un speaker
    
    Returns:
        200: Speaker supprimé
        404: Speaker non trouvé
    """
    speaker_service.delete_speaker(speaker_id)
    
    return jsonify({
        'success': True,
        'message': f"Speaker deleted successfully"
    }), 200
