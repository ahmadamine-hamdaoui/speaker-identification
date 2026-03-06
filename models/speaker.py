"""
Modèle de données pour un Speaker (Locuteur)
"""
from typing import Optional, List
from dataclasses import dataclass, field
import numpy as np
from datetime import datetime


@dataclass
class Speaker:
    """
    Représente un locuteur enregistré dans le système
    """
    id: str
    name: str
    embedding: np.ndarray
    n_utterances: int
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: dict = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        """Convertit le speaker en dictionnaire (pour JSON)"""
        return {
            'id': self.id,
            'name': self.name,
            'n_utterances': self.n_utterances,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'metadata': self.metadata
        }
    
    def to_storage_dict(self) -> dict:
        """Convertit pour le stockage (inclut l'embedding)"""
        return {
            'id': self.id,
            'name': self.name,
            'embedding': self.embedding,
            'n_utterances': self.n_utterances,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'metadata': self.metadata
        }
    
    @staticmethod
    def from_storage_dict(data: dict) -> 'Speaker':
        """Crée un Speaker depuis les données stockées"""
        return Speaker(
            id=data['id'],
            name=data['name'],
            embedding=data['embedding'],
            n_utterances=data['n_utterances'],
            created_at=data.get('created_at', datetime.now()),
            updated_at=data.get('updated_at', datetime.now()),
            metadata=data.get('metadata', {})
        )
    
    def update_embedding(self, new_embedding: np.ndarray, additional_samples: int):
        """Met à jour l'embedding avec de nouveaux échantillons"""
        # Moyenne pondérée des embeddings
        old_weight = self.n_utterances
        new_weight = additional_samples
        total_weight = old_weight + new_weight
        
        self.embedding = (self.embedding * old_weight + new_embedding * new_weight) / total_weight
        # Normalisation L2
        self.embedding = self.embedding / (np.linalg.norm(self.embedding) + 1e-12)
        self.n_utterances = total_weight
        self.updated_at = datetime.now()
