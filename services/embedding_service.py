"""
Service pour l'extraction d'embeddings vocaux
Utilise WeSpeaker pour extraire les caractéristiques vocales
"""
import os
import numpy as np
import wespeakerruntime as wespeaker
from typing import List
from config import Config
from utils.audio_converter import convert_audio_to_wav
from utils.exceptions import AudioProcessingError


class EmbeddingService:
    """Service d'extraction d'embeddings vocaux"""
    
    def __init__(self):
        """Initialise le modèle WeSpeaker"""
        try:
            self.speaker_runtime = wespeaker.Speaker(lang=Config.WESPEAKER_LANG)
            print(f"[INFO] WeSpeaker model loaded (lang: {Config.WESPEAKER_LANG})")
        except Exception as e:
            raise AudioProcessingError(f"Failed to load WeSpeaker model: {str(e)}")
    
    def extract_embedding(self, audio_path: str) -> np.ndarray:
        """
        Extrait l'embedding d'un fichier audio
        
        Args:
            audio_path: Chemin du fichier audio
        
        Returns:
            Embedding normalisé (vecteur numpy)
        
        Raises:
            AudioProcessingError: Si l'extraction échoue
        """
        print(f"\n[DEBUG] 🎵 === EXTRACT EMBEDDING ===")
        print(f"[DEBUG] 📂 Input file: {audio_path}")
        print(f"[DEBUG] 📁 File exists: {os.path.exists(audio_path)}")
        
        if os.path.exists(audio_path):
            file_size = os.path.getsize(audio_path)
            print(f"[DEBUG] 📊 File size: {file_size} bytes ({file_size / 1024:.2f} KB)")
            print(f"[DEBUG] 📝 File extension: {os.path.splitext(audio_path)[1]}")
        
        temp_wav = None
        
        try:
            # Convert to WAV if needed
            if not audio_path.lower().endswith('.wav'):
                print(f"[DEBUG] 🔄 File is NOT .wav, conversion needed")
                print(f"[DEBUG] 🚀 Calling convert_audio_to_wav()")
                temp_wav = convert_audio_to_wav(audio_path)
                processing_path = temp_wav
                print(f"[DEBUG] ✅ Conversion complete, using: {processing_path}")
            else:
                print(f"[DEBUG] ✅ File is already .wav, no conversion needed")
                processing_path = audio_path
            
            print(f"[DEBUG] 🎤 Extracting embedding from: {processing_path}")
            print(f"[DEBUG] ⚙️ Resample rate: {Config.SAMPLE_RATE}")
            
            # Extract embedding
            embedding = self.speaker_runtime.extract_embedding(
                processing_path,
                resample_rate=Config.SAMPLE_RATE
            )
            
            print(f"[DEBUG] ✅ Embedding extracted (raw)")
            
            # Convert to numpy and normalize
            embedding = np.asarray(embedding, dtype=np.float32).reshape(-1)
            embedding = embedding / (np.linalg.norm(embedding) + 1e-12)
            
            print(f"[DEBUG] ✅ Embedding normalized (dim: {len(embedding)})")
            print(f"[DEBUG] 📊 Embedding shape: {embedding.shape}")
            print(f"[DEBUG] 📊 Embedding norm: {np.linalg.norm(embedding):.6f}")
            print("[DEBUG] === END EXTRACT EMBEDDING ===\n")
            
            return embedding
            
        except Exception as e:
            print(f"[DEBUG] ❌ ERROR during embedding extraction: {str(e)}")
            print(f"[DEBUG] ❌ Exception type: {type(e).__name__}")
            import traceback
            print(f"[DEBUG] ❌ Traceback:\n{traceback.format_exc()}")
            raise AudioProcessingError(f"Failed to extract embedding: {str(e)}")
        
        finally:
            # Clean up temp file
            if temp_wav and os.path.exists(temp_wav):
                try:
                    print(f"[DEBUG] 🗑️ Cleaning up temp WAV: {temp_wav}")
                    os.remove(temp_wav)
                    print(f"[DEBUG] ✅ Temp WAV removed")
                except Exception as cleanup_error:
                    print(f"[DEBUG] ⚠️ Failed to remove temp WAV: {cleanup_error}")
                    pass
    
    def extract_multiple_embeddings(self, audio_paths: List[str]) -> List[np.ndarray]:
        """
        Extrait les embeddings de plusieurs fichiers audio
        
        Args:
            audio_paths: Liste de chemins de fichiers audio
        
        Returns:
            Liste d'embeddings
        """
        print(f"\n[DEBUG] 🎵 === EXTRACT MULTIPLE EMBEDDINGS ===")
        print(f"[DEBUG] 📦 Number of files: {len(audio_paths)}")
        
        embeddings = []
        
        for idx, path in enumerate(audio_paths):
            print(f"[DEBUG] 📄 Processing file {idx + 1}/{len(audio_paths)}: {path}")
            try:
                emb = self.extract_embedding(path)
                embeddings.append(emb)
                print(f"[DEBUG] ✅ File {idx + 1} processed successfully")
            except Exception as e:
                print(f"[DEBUG] ❌ Failed to extract embedding from {path}: {e}")
                continue
        
        print(f"[DEBUG] 📊 Successfully extracted {len(embeddings)}/{len(audio_paths)} embeddings")
        
        if len(embeddings) == 0:
            print(f"[DEBUG] ❌ No valid embeddings extracted!")
            raise AudioProcessingError("No valid embeddings extracted from audio files")
        
        print("[DEBUG] === END EXTRACT MULTIPLE EMBEDDINGS ===\n")
        return embeddings
    
    def average_embeddings(self, embeddings: List[np.ndarray]) -> np.ndarray:
        """
        Calcule la moyenne de plusieurs embeddings
        
        Args:
            embeddings: Liste d'embeddings
        
        Returns:
            Embedding moyen normalisé
        """
        print(f"\n[DEBUG] 📊 === AVERAGE EMBEDDINGS ===")
        print(f"[DEBUG] 📦 Number of embeddings: {len(embeddings)}")
        
        if not embeddings:
            raise ValueError("Cannot average empty list of embeddings")
        
        # Stack and compute mean
        emb_matrix = np.vstack(embeddings)
        print(f"[DEBUG] 📐 Matrix shape: {emb_matrix.shape}")
        
        mean_emb = np.mean(emb_matrix, axis=0)
        print(f"[DEBUG] 📊 Mean embedding shape: {mean_emb.shape}")
        
        # Normalize
        mean_emb = mean_emb / (np.linalg.norm(mean_emb) + 1e-12)
        print(f"[DEBUG] ✅ Normalized mean embedding (norm: {np.linalg.norm(mean_emb):.6f})")
        print("[DEBUG] === END AVERAGE EMBEDDINGS ===\n")
        
        return mean_emb.astype(np.float32)
