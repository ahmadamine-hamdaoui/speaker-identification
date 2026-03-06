"""
Validateurs pour les entrées de l'API
"""
import os
import re
from typing import List
from werkzeug.datastructures import FileStorage
from config import Config
from utils.exceptions import ValidationError, InvalidAudioFormatError


def validate_speaker_name(name: str) -> str:
    """
    Valide un nom de speaker
    
    Args:
        name: Nom à valider
    
    Returns:
        Nom nettoyé
    
    Raises:
        ValidationError: Si le nom est invalide
    """
    if not name or not name.strip():
        raise ValidationError("Speaker name is required")
    
    name = name.strip()
    
    if len(name) < 2:
        raise ValidationError("Speaker name must be at least 2 characters")
    
    if len(name) > 50:
        raise ValidationError("Speaker name must be less than 50 characters")
    
    # Allow alphanumeric, spaces, hyphens, underscores
    if not re.match(r'^[a-zA-Z0-9\s\-_]+$', name):
        raise ValidationError(
            "Speaker name can only contain letters, numbers, spaces, hyphens and underscores"
        )
    
    return name


def validate_audio_file(file: FileStorage) -> None:
    """
    Valide un fichier audio uploadé
    
    Args:
        file: Fichier uploadé
    
    Raises:
        InvalidAudioFormatError: Si le fichier est invalide
    """
    if not file or not file.filename:
        raise InvalidAudioFormatError("No audio file provided")
    
    # Check extension
    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    if ext not in Config.ALLOWED_AUDIO_EXTENSIONS:
        raise InvalidAudioFormatError(
            f"Invalid audio format. Allowed: {', '.join(Config.ALLOWED_AUDIO_EXTENSIONS)}"
        )


def validate_audio_files(files: List[FileStorage], min_count: int = None, max_count: int = None) -> None:
    """
    Valide une liste de fichiers audio
    
    Args:
        files: Liste de fichiers uploadés
        min_count: Nombre minimum de fichiers
        max_count: Nombre maximum de fichiers
    
    Raises:
        ValidationError: Si la validation échoue
    """
    if not files or len(files) == 0:
        raise ValidationError("At least one audio file is required")
    
    if min_count and len(files) < min_count:
        raise ValidationError(f"At least {min_count} audio files required")
    
    if max_count and len(files) > max_count:
        raise ValidationError(f"Maximum {max_count} audio files allowed")
    
    # Validate each file
    for file in files:
        validate_audio_file(file)


def validate_confidence_threshold(threshold: float) -> float:
    """
    Valide un seuil de confiance
    
    Args:
        threshold: Seuil à valider
    
    Returns:
        Seuil validé
    
    Raises:
        ValidationError: Si le seuil est invalide
    """
    try:
        threshold = float(threshold)
    except (TypeError, ValueError):
        raise ValidationError("Confidence threshold must be a number")
    
    if not 0.0 <= threshold <= 1.0:
        raise ValidationError("Confidence threshold must be between 0.0 and 1.0")
    
    return threshold


def validate_speaker_id(speaker_id: str) -> str:
    """
    Valide un ID de speaker
    
    Args:
        speaker_id: ID à valider
    
    Returns:
        ID validé
    
    Raises:
        ValidationError: Si l'ID est invalide
    """
    if not speaker_id or not speaker_id.strip():
        raise ValidationError("Speaker ID is required")
    
    # Basic alphanumeric validation
    if not re.match(r'^[a-zA-Z0-9\-_]+$', speaker_id):
        raise ValidationError("Invalid speaker ID format")
    
    return speaker_id.strip()
