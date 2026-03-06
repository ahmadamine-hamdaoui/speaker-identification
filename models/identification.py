"""
Modèle de données pour les résultats d'identification
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class IdentificationResult:
    """
    Représente le résultat d'une identification de locuteur
    """
    speaker_id: Optional[str]
    speaker_name: str
    confidence: float
    is_known: bool
    threshold: float
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def to_dict(self) -> dict:
        """Convertit le résultat en dictionnaire pour JSON"""
        return {
            'speaker_id': self.speaker_id,
            'speaker_name': self.speaker_name,
            'confidence': round(float(self.confidence), 4),
            'is_known': self.is_known,
            'threshold': self.threshold,
            'timestamp': self.timestamp.isoformat()
        }
