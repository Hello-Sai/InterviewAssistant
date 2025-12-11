import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project Directories
ROOT_DIR = Path(__file__).parent.parent
DATA_DIR = ROOT_DIR / "data"
MODELS_DIR = ROOT_DIR / "models"
AUDIO_DIR = ROOT_DIR / "audio_files"
CACHE_DIR = ROOT_DIR / "cache"

# Create necessary directories
for directory in [DATA_DIR, MODELS_DIR, AUDIO_DIR, CACHE_DIR]:
    try:
        directory.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"[ERROR] Failed to create directory {directory}: {e}")
        sys.exit(1)

# Audio Configuration
AUDIO_CONFIG = {
    'format': 'pyaudio.paInt16',
    'channels': 1,
    'rate': 16000,
    'chunk': 4096,  # Reduced chunk size for better performance
    'silence_threshold': 500,  # Adjust based on your microphone
    'silence_duration': 1.5,   # seconds of silence to stop recording
    'timeout': 10.0,          # Max recording time in seconds
    'audio_dir': str(AUDIO_DIR),
    'cache_dir': str(CACHE_DIR)
}

# ChromaDB Configuration
CHROMA_SETTINGS = {
    'persist_directory': str(DATA_DIR / "chroma_db"),
    'anonymized_telemetry': False,
    'anonymized_telemetry': False
}

# Ollama Configuration
OLLAMA_CONFIG = {
    'model': 'mistral:7b',
    'temperature': 0.7,
    'max_tokens': 500
}

# Document Processing
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
