# interview_assistant/audio/stt.py
import os
import wave
import json
import time
import logging
from typing import Optional, Dict, Any
from pathlib import Path
import numpy as np

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import optional dependencies
try:
    import pyaudio
    from vosk import Model, KaldiRecognizer
    VOSK_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Some STT dependencies not available: {e}")
    VOSK_AVAILABLE = False

class SpeechToText:
    """Speech-to-text engine with error handling and timeouts."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the STT engine."""
        self.config = config or {}
        self.audio = None
        self.stream = None
        self.recognizer = None
        self.model = None
        self.is_listening = False
        self._init_audio()
        
        if VOSK_AVAILABLE:
            self._load_model()
    
    def _init_audio(self):
        """Initialize the audio system."""
        try:
            self.audio = pyaudio.PyAudio()
            self.audio_ready = True
        except Exception as e:
            logger.error(f"Failed to initialize audio: {e}")
            self.audio_ready = False
    
    def _load_model(self):
        """Load the Vosk model."""
        try:
            model_path = self.config.get('model_path') or os.path.expanduser("~/vosk-models/vosk-model-small-en-us-0.15")
            if not os.path.exists(model_path):
                logger.error(f"Vosk model not found at {model_path}")
                return
                
            self.model = Model(model_path)
            self.recognizer = KaldiRecognizer(
                self.model, 
                self.config.get('rate', 16000)
            )
            logger.info("Vosk model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load Vosk model: {e}")

    def start_listening(self) -> bool:
        """Start the audio stream."""
        if not self.audio_ready or not self.recognizer:
            logger.error("Audio or recognizer not ready")
            return False
            
        try:
            if self.stream is not None:
                self.stop_listening()
                
            self.stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=self.config.get('channels', 1),
                rate=self.config.get('rate', 16000),
                input=True,
                frames_per_buffer=self.config.get('chunk', 4096)
            )
            self.is_listening = True
            self.recognizer.Reset()
            return True
            
        except Exception as e:
            logger.error(f"Error starting audio stream: {e}")
            self.is_listening = False
            return False

    def stop_listening(self):
        """Stop the audio stream."""
        if self.stream is not None:
            try:
                self.stream.stop_stream()
                self.stream.close()
            except:
                pass
            finally:
                self.stream = None
                self.is_listening = False

    def listen(self, timeout: float = 10.0) -> Optional[str]:
        """Listen for speech and return the recognized text."""
        if not self.start_listening():
            return None
            
        try:
            start_time = time.time()
            result_text = []
            
            print("\nListening... (Press Ctrl+C to stop)")
            while time.time() - start_time < timeout:
                try:
                    data = self.stream.read(
                        self.config.get('chunk', 4096),
                        exception_on_overflow=False
                    )
                    
                    if self.recognizer.AcceptWaveform(data):
                        result = json.loads(self.recognizer.Result())
                        if 'text' in result and result['text'].strip():
                            result_text.append(result['text'].strip())
                            
                except KeyboardInterrupt:
                    print("\nStopped by user")
                    break
                except Exception as e:
                    logger.error(f"Error during recognition: {e}")
                    break
                    
            # Process any remaining audio
            if result_text:
                result = json.loads(self.recognizer.FinalResult())
                if 'text' in result and result['text'].strip():
                    result_text.append(result['text'].strip())
                    
            return ' '.join(result_text) if result_text else None
                
        except Exception as e:
            logger.error(f"Error in listen: {e}")
            return None
        finally:
            self.stop_listening()

    def __del__(self):
        """Clean up resources."""
        self.stop_listening()
        if hasattr(self, 'audio') and self.audio:
            try:
                self.audio.terminate()
            except:
                pass