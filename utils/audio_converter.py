"""
Convertisseur audio pour transformer différents formats en WAV
"""
import os
import uuid
from pydub import AudioSegment
from config import Config
from utils.exceptions import AudioProcessingError, InvalidAudioFormatError


def convert_audio_to_wav(input_path: str, output_path: str = None) -> str:
    """
    Convertit un fichier audio en WAV 16kHz mono
    
    Args:
        input_path: Chemin du fichier audio source
        output_path: Chemin du fichier WAV de sortie (optionnel)
    
    Returns:
        Chemin du fichier WAV converti
    
    Raises:
        AudioProcessingError: Si la conversion échoue
    """
    print(f"\n[DEBUG] 🔄 === AUDIO CONVERSION ===")
    print(f"[DEBUG] 📂 Input path: {input_path}")
    print(f"[DEBUG] 📁 Output path: {output_path if output_path else 'auto-generated'}")
    
    if not os.path.exists(input_path):
        print(f"[DEBUG] ❌ Input file NOT found!")
        raise InvalidAudioFormatError(f"Audio file not found: {input_path}")
    
    input_size = os.path.getsize(input_path)
    print(f"[DEBUG] 📊 Input file size: {input_size} bytes ({input_size / 1024:.2f} KB)")
    print(f"[DEBUG] 📝 Input extension: {os.path.splitext(input_path)[1]}")
    
    if output_path is None:
        # Utiliser le dossier temp
        filename = f"{uuid.uuid4()}.wav"
        output_path = os.path.join(Config.TEMP_FOLDER, filename)
        print(f"[DEBUG] 🆕 Generated output path: {output_path}")
    
    try:
        print(f"[DEBUG] 📖 Loading audio file with pydub...")
        
        # Load audio with pydub (auto-detect format)
        audio = AudioSegment.from_file(input_path)
        
        print(f"[DEBUG] ✅ Audio loaded successfully")
        print(f"[DEBUG] 📊 Channels: {audio.channels}, Sample rate: {audio.frame_rate}Hz, Duration: {len(audio)/1000:.2f}s")
        
        # Convert to mono and resample to target sample rate
        audio = audio.set_channels(1)  # Convert to mono
        audio = audio.set_frame_rate(Config.SAMPLE_RATE)  # Resample to target sample rate
        
        print(f"[DEBUG] 🔄 Converted to mono and resampled to {Config.SAMPLE_RATE}Hz")
        
        # Export as WAV with 16-bit PCM
        print(f"[DEBUG] 💾 Exporting to WAV format...")
        audio.export(output_path, format="wav", parameters=["-ac", "1", "-ar", str(Config.SAMPLE_RATE)])
        
        if os.path.exists(output_path):
            output_size = os.path.getsize(output_path)
            print(f"[DEBUG] ✅ WAV file created successfully")
            print(f"[DEBUG] 📊 Output file size: {output_size} bytes ({output_size / 1024:.2f} KB)")
            print(f"[DEBUG] 📁 Output path: {output_path}")
        else:
            print(f"[DEBUG] ❌ Output file NOT created!")
        
        print(f"[DEBUG] === END AUDIO CONVERSION ===\n")
        
        return output_path
        
    except Exception as e:
        print(f"[DEBUG] ❌ Conversion ERROR: {str(e)}")
        print(f"[DEBUG] ❌ Exception type: {type(e).__name__}")
        import traceback
        print(f"[DEBUG] ❌ Traceback:\n{traceback.format_exc()}")
        raise AudioProcessingError(f"Failed to convert audio: {str(e)}")


def get_audio_duration(file_path: str) -> float:
    """
    Obtient la durée d'un fichier audio en secondes
    
    Args:
        file_path: Chemin du fichier audio
    
    Returns:
        Durée en secondes
    """
    try:
        # Get duration using pydub
        audio = AudioSegment.from_file(file_path)
        duration = len(audio) / 1000.0  # Convert milliseconds to seconds
        return duration
    except Exception as e:
        raise AudioProcessingError(f"Failed to get audio duration: {str(e)}")
