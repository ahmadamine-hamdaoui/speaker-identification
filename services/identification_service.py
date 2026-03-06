"""
Service d'identification de speakers
Logique métier pour identifier un speaker depuis un audio
"""
import numpy as np
import os
from typing import Tuple
from models import IdentificationResult, Speaker
from services.embedding_service import EmbeddingService
from repositories import SpeakerRepository
from utils import validate_confidence_threshold
from utils.exceptions import NoSpeakersEnrolledError
from config import Config
from scipy.spatial.distance import cosine


class IdentificationService:
    """Service d'identification de locuteurs"""
    
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.repository = SpeakerRepository()
    
    def identify_from_audio(self, audio_path: str, threshold: float = None) -> IdentificationResult:
        """
        Identifie un speaker depuis un fichier audio
        
        Args:
            audio_path: Chemin du fichier audio
            threshold: Seuil de confiance (0.0 à 1.0)
        
        Returns:
            Résultat d'identification
        
        Raises:
            NoSpeakersEnrolledError: Si aucun speaker n'est enregistré
        """
        print("\n[DEBUG] 🔍 === IDENTIFICATION SERVICE - identify_from_audio ===")
        print(f"[DEBUG] 📂 Audio path received: {audio_path}")
        print(f"[DEBUG] 📁 File exists: {os.path.exists(audio_path)}")
        
        if os.path.exists(audio_path):
            file_size = os.path.getsize(audio_path)
            print(f"[DEBUG] 📊 File size: {file_size} bytes ({file_size / 1024:.2f} KB)")
            print(f"[DEBUG] 📝 File extension: {os.path.splitext(audio_path)[1]}")
        else:
            print(f"[DEBUG] ❌ WARNING: File does not exist!")
        
        # Default threshold
        if threshold is None:
            threshold = Config.DEFAULT_CONFIDENCE_THRESHOLD
            print(f"[DEBUG] 🎯 Using default threshold: {threshold}")
        else:
            threshold = validate_confidence_threshold(threshold)
            print(f"[DEBUG] 🎯 Using provided threshold: {threshold}")
        
        # Check if any speakers enrolled
        speakers = self.repository.find_all()
        print(f"[DEBUG] 👥 Speakers enrolled: {len(speakers)}")
        
        if not speakers:
            print(f"[DEBUG] ❌ No speakers enrolled!")
            raise NoSpeakersEnrolledError("No speakers enrolled in the system")
        
        for speaker in speakers:
            print(f"[DEBUG]    - {speaker.name} (ID: {speaker.id})")
        
        # Extract embedding from query audio
        print(f"[DEBUG] 🚀 Calling embedding_service.extract_embedding()")
        query_embedding = self.embedding_service.extract_embedding(audio_path)
        print(f"[DEBUG] ✅ Query embedding extracted (dim: {len(query_embedding)})")
        
        # Find best match
        print(f"[DEBUG] 🔎 Finding best match among {len(speakers)} speakers")
        best_speaker, similarity = self._find_best_match(query_embedding, speakers)
        print(f"[DEBUG] ✅ Best match found: {best_speaker.name} (similarity: {similarity:.4f})")
        
        # Check if above threshold
        if similarity >= threshold:
            print(f"[DEBUG] ✅ Confidence {similarity:.4f} >= threshold {threshold} → KNOWN speaker")
            result = IdentificationResult(
                speaker_id=best_speaker.id,
                speaker_name=best_speaker.name,
                confidence=similarity,
                is_known=True,
                threshold=threshold
            )
        else:
            print(f"[DEBUG] ❌ Confidence {similarity:.4f} < threshold {threshold} → UNKNOWN speaker")
            result = IdentificationResult(
                speaker_id=None,
                speaker_name="unknown",
                confidence=similarity,
                is_known=False,
                threshold=threshold
            )
        
        print("[DEBUG] === END IDENTIFICATION SERVICE ===\n")
        return result
    
    def _find_best_match(self, query_embedding: np.ndarray, speakers: list) -> Tuple[Speaker, float]:
        """
        Trouve le speaker le plus proche de l'embedding requête
        
        Args:
            query_embedding: Embedding de l'audio à identifier
            speakers: Liste des speakers enregistrés
        
        Returns:
            Tuple (meilleur speaker, similarité cosinus)
        """
        print(f"[DEBUG] 🧮 Computing similarities...")
        best_speaker = None
        best_similarity = -1.0
        
        for speaker in speakers:
            # Compute cosine similarity (1 - cosine distance)
            similarity = 1.0 - cosine(query_embedding, speaker.embedding)
            print(f"[DEBUG]    - {speaker.name}: {similarity:.4f}")
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_speaker = speaker
        
        print(f"[INFO] Best match: {best_speaker.name} (confidence: {best_similarity:.4f})")
        return best_speaker, best_similarity
    
    def verify_speaker(self, audio_path: str, speaker_id: str, threshold: float = None) -> IdentificationResult:
        """
        Vérifie si l'audio correspond à un speaker spécifique
        
        Args:
            audio_path: Chemin du fichier audio
            speaker_id: ID du speaker à vérifier
            threshold: Seuil de confiance
        
        Returns:
            Résultat de vérification
        """
        if threshold is None:
            threshold = Config.DEFAULT_CONFIDENCE_THRESHOLD
        else:
            threshold = validate_confidence_threshold(threshold)
        
        # Get speaker
        speaker = self.repository.find_by_id(speaker_id)
        if not speaker:
            raise NoSpeakersEnrolledError(f"Speaker with ID '{speaker_id}' not found")
        
        # Extract embedding
        query_embedding = self.embedding_service.extract_embedding(audio_path)
        
        # Compute similarity
        similarity = 1.0 - cosine(query_embedding, speaker.embedding)
        
        return IdentificationResult(
            speaker_id=speaker.id if similarity >= threshold else None,
            speaker_name=speaker.name if similarity >= threshold else "unknown",
            confidence=similarity,
            is_known=similarity >= threshold,
            threshold=threshold
        )
