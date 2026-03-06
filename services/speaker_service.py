"""
Service métier pour la gestion des speakers
Contient toute la logique d'enrôlement et de mise à jour des speakers
"""
import os
import uuid
from typing import List, Optional
from datetime import datetime

from models import Speaker
from repositories import SpeakerRepository
from services.embedding_service import EmbeddingService
from utils import validate_speaker_name
from utils.exceptions import (
    SpeakerNotFoundError,
    SpeakerAlreadyExistsError,
    InsufficientSamplesError
)
from config import Config


class SpeakerService:
    """Service de gestion des speakers"""
    
    def __init__(self):
        self.repository = SpeakerRepository()
        self.embedding_service = EmbeddingService()
    
    def get_all_speakers(self) -> List[Speaker]:
        """Récupère tous les speakers enregistrés"""
        return self.repository.find_all()
    
    def get_speaker_by_id(self, speaker_id: str) -> Speaker:
        """
        Récupère un speaker par son ID
        
        Raises:
            SpeakerNotFoundError: Si le speaker n'existe pas
        """
        speaker = self.repository.find_by_id(speaker_id)
        if not speaker:
            raise SpeakerNotFoundError(f"Speaker with ID '{speaker_id}' not found")
        return speaker
    
    def create_speaker(self, name: str, audio_file_paths: List[str]) -> Speaker:
        """
        Crée un nouveau speaker avec enrôlement vocal
        
        Args:
            name: Nom du speaker
            audio_file_paths: Chemins des fichiers audio d'entraînement
        
        Returns:
            Speaker créé
        
        Raises:
            SpeakerAlreadyExistsError: Si un speaker avec ce nom existe déjà
            InsufficientSamplesError: Si pas assez d'échantillons
        """
        # Validate name
        name = validate_speaker_name(name)
        
        # Check if exists
        if self.repository.exists_by_name(name):
            raise SpeakerAlreadyExistsError(f"Speaker '{name}' already exists")
        
        # Validate sample count
        if len(audio_file_paths) < Config.MIN_ENROLLMENT_SAMPLES:
            raise InsufficientSamplesError(
                f"At least {Config.MIN_ENROLLMENT_SAMPLES} audio samples required for enrollment"
            )
        
        # Extract embeddings
        embeddings = self.embedding_service.extract_multiple_embeddings(audio_file_paths)
        
        # Average embeddings
        mean_embedding = self.embedding_service.average_embeddings(embeddings)
        
        # Create speaker
        speaker = Speaker(
            id=str(uuid.uuid4()),
            name=name,
            embedding=mean_embedding,
            n_utterances=len(embeddings),
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        # Save
        self.repository.save(speaker)
        
        print(f"[INFO] Created speaker '{name}' with {len(embeddings)} samples")
        return speaker
    
    def update_speaker(self, speaker_id: str, additional_audio_paths: List[str]) -> Speaker:
        """
        Met à jour un speaker avec de nouveaux échantillons audio
        
        Args:
            speaker_id: ID du speaker
            additional_audio_paths: Nouveaux fichiers audio
        
        Returns:
            Speaker mis à jour
        """
        # Get existing speaker
        speaker = self.get_speaker_by_id(speaker_id)
        
        # Extract new embeddings
        new_embeddings = self.embedding_service.extract_multiple_embeddings(additional_audio_paths)
        
        # Average new embeddings
        new_mean_embedding = self.embedding_service.average_embeddings(new_embeddings)
        
        # Update speaker embedding
        speaker.update_embedding(new_mean_embedding, len(new_embeddings))
        
        # Save
        self.repository.save(speaker)
        
        print(f"[INFO] Updated speaker '{speaker.name}' with {len(new_embeddings)} new samples")
        return speaker
    
    def delete_speaker(self, speaker_id: str) -> bool:
        """
        Supprime un speaker
        
        Args:
            speaker_id: ID du speaker à supprimer
        
        Returns:
            True si supprimé, False sinon
        
        Raises:
            SpeakerNotFoundError: Si le speaker n'existe pas
        """
        if not self.repository.exists_by_id(speaker_id):
            raise SpeakerNotFoundError(f"Speaker with ID '{speaker_id}' not found")
        
        return self.repository.delete(speaker_id)
    
    def get_speaker_count(self) -> int:
        """Retourne le nombre de speakers enregistrés"""
        return self.repository.count()
