"""
Repository pour la gestion des données des speakers (CRUD)
Pattern Repository pour séparer la logique d'accès aux données
"""
import os
import pickle
from typing import List, Optional
from models import Speaker
from config import Config
from utils.exceptions import SpeakerNotFoundError


class SpeakerRepository:
    """Gère la persistance des speakers"""
    
    def __init__(self, storage_path: str = None):
        self.storage_path = storage_path or Config.SPEAKER_PROFILES_PATH
        self._ensure_storage_exists()
    
    def _ensure_storage_exists(self):
        """Crée le fichier de stockage s'il n'existe pas"""
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        if not os.path.exists(self.storage_path):
            self._save_all([])
    
    def _load_all(self) -> List[Speaker]:
        """Charge tous les speakers depuis le stockage"""
        try:
            with open(self.storage_path, 'rb') as f:
                data = pickle.load(f)
            return [Speaker.from_storage_dict(d) for d in data]
        except (FileNotFoundError, EOFError):
            return []
    
    def _save_all(self, speakers: List[Speaker]):
        """Sauvegarde tous les speakers"""
        data = [s.to_storage_dict() for s in speakers]
        with open(self.storage_path, 'wb') as f:
            pickle.dump(data, f)
    
    def find_all(self) -> List[Speaker]:
        """Récupère tous les speakers"""
        return self._load_all()
    
    def find_by_id(self, speaker_id: str) -> Optional[Speaker]:
        """Trouve un speaker par son ID"""
        speakers = self._load_all()
        return next((s for s in speakers if s.id == speaker_id), None)
    
    def find_by_name(self, name: str) -> Optional[Speaker]:
        """Trouve un speaker par son nom"""
        speakers = self._load_all()
        return next((s for s in speakers if s.name.lower() == name.lower()), None)
    
    def exists_by_id(self, speaker_id: str) -> bool:
        """Vérifie si un speaker existe par ID"""
        return self.find_by_id(speaker_id) is not None
    
    def exists_by_name(self, name: str) -> bool:
        """Vérifie si un speaker existe par nom"""
        return self.find_by_name(name) is not None
    
    def save(self, speaker: Speaker) -> Speaker:
        """Sauvegarde ou met à jour un speaker"""
        speakers = self._load_all()
        
        # Update if exists
        existing_index = next(
            (i for i, s in enumerate(speakers) if s.id == speaker.id),
            None
        )
        
        if existing_index is not None:
            speakers[existing_index] = speaker
        else:
            speakers.append(speaker)
        
        self._save_all(speakers)
        print(f"[INFO] Saved speaker: {speaker.name} (ID: {speaker.id})")
        return speaker
    
    def delete(self, speaker_id: str) -> bool:
        """Supprime un speaker par ID"""
        speakers = self._load_all()
        initial_count = len(speakers)
        
        speakers = [s for s in speakers if s.id != speaker_id]
        
        if len(speakers) == initial_count:
            return False
        
        self._save_all(speakers)
        print(f"[INFO] Deleted speaker with ID: {speaker_id}")
        return True
    
    def count(self) -> int:
        """Compte le nombre de speakers enregistrés"""
        return len(self._load_all())
    
    def clear_all(self):
        """Supprime tous les speakers (attention!)"""
        self._save_all([])
        print("[WARNING] All speakers cleared from database")
