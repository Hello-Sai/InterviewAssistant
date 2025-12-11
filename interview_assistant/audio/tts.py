# interview_assistant/audio/tts.py
import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import tempfile
import hashlib

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import optional dependencies
try:
    from gtts import gTTS
    import pygame
    TTS_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Some TTS dependencies not available: {e}")
    TTS_AVAILABLE = False

class TextToSpeech:
    """Text-to-speech engine with caching and error handling."""
    
    def __init__(self, cache_dir: Optional[str] = None):
        """Initialize the TTS engine."""
        self.cache_dir = Path(cache_dir) if cache_dir else Path(__file__).parent.parent.parent / "cache" / "tts"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._init_audio()
        
    def _init_audio(self):
        """Initialize the audio system with error handling."""
        try:
            pygame.mixer.init()
            self.audio_ready = True
        except Exception as e:
            logger.error(f"Failed to initialize audio: {e}")
            self.audio_ready = False

    def speak(self, text: str, lang: str = 'en', slow: bool = False) -> bool:
        """Convert text to speech and play it."""
        if not text.strip():
            logger.warning("Empty text provided for TTS")
            return False
            
        if not TTS_AVAILABLE:
            logger.error("TTS dependencies not available")
            return False
            
        try:
            # Generate a unique filename for the text
            text_hash = hashlib.md5(f"{text}_{lang}_{slow}".encode()).hexdigest()
            audio_file = self.cache_dir / f"{text_hash}.mp3"
            
            # Generate speech if not in cache
            if not audio_file.exists():
                tts = gTTS(text=text, lang=lang, slow=slow)
                with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as f:
                    temp_path = f.name
                
                tts.save(temp_path)
                # Move to cache
                Path(temp_path).replace(audio_file)
            
            # Play the audio
            return self._play_audio(str(audio_file))
            
        except Exception as e:
            logger.error(f"Error in TTS: {e}")
            return False

    def _play_audio(self, filepath: str) -> bool:
        """Safely play an audio file."""
        if not self.audio_ready:
            logger.error("Audio system not ready")
            return False
            
        try:
            # Stop any currently playing audio
            pygame.mixer.music.stop()
            
            # Load and play the audio
            pygame.mixer.music.load(filepath)
            pygame.mixer.music.play()
            
            # Wait for playback to finish
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
                
            return True
            
        except Exception as e:
            logger.error(f"Error playing audio: {e}")
            return False
        finally:
            # Always unload the music to free resources
            try:
                pygame.mixer.music.unload()
            except:
                pass

    def __del__(self):
        """Clean up resources."""
        try:
            if 'pygame' in globals():
                pygame.mixer.quit()
        except:
            pass