import pytest
import os
import time
from pathlib import Path
from unittest.mock import patch, MagicMock
from interview_assistant.audio.tts import TextToSpeech
from interview_assistant.config import AUDIO_DIR

# Create test directory for TTS cache
TEST_TTS_DIR = AUDIO_DIR / "test_tts_cache"

def test_tts_initialization():
    """Test that the TextToSpeech class initializes correctly."""
    tts = TextToSpeech()
    try:
        assert tts is not None
        assert tts.temp_dir.exists()
        assert tts.current_file is None
    finally:
        # Clean up
        tts.stop()

def test_tts_speak():
    """Test text-to-speech conversion and playback."""
    tts = TextToSpeech()
    test_text = "This is a test."
    
    # Mock pygame.mixer to avoid actual audio playback during tests
    with patch('pygame.mixer.music') as mock_mixer:
        tts.speak(test_text)
        
        # Verify that the mixer was called to play the audio
        assert mock_mixer.load.called
        assert mock_mixer.play.called
        
        # Get the file that was loaded
        loaded_file = mock_mixer.load.call_args[0][0]
        assert str(tts.temp_dir) in loaded_file
        assert loaded_file.endswith('.mp3')
        
        # Clean up any created files
        if os.path.exists(loaded_file):
            os.remove(loaded_file)
    
    tts.stop()

def test_tts_stop():
    """Test stopping audio playback."""
    tts = TextToSpeech()
    
    with patch('pygame.mixer.music') as mock_mixer:
        # First make it think something is playing
        tts.current_file = "dummy_file.mp3"
        mock_mixer.get_busy.return_value = True
        
        # Call stop
        tts.stop()
        
        # Verify stop was called
        mock_mixer.stop.assert_called_once()
        mock_mixer.unload.assert_called_once()
        assert tts.current_file is None
    
    tts.stop()

def test_tts_caching():
    """Test that TTS results are cached."""
    tts = TextToSpeech()
    test_text = "This is a caching test."
    
    with patch('gtts.gTTS') as mock_gtts:
        # First call - should create the file
        mock_instance = MagicMock()
        mock_gtts.return_value = mock_instance
        
        tts.speak(test_text)
        assert mock_gtts.called
        assert mock_instance.save.called
        
        # Get the saved file path
        saved_file = mock_instance.save.call_args[0][0]
        
        # Reset mock for second call
        mock_gtts.reset_mock()
        mock_instance.reset_mock()
        
        # Second call with same text - should use cache
        tts.speak(test_text)
        assert not mock_gtts.called  # Should not call gTTS again
        
        # Clean up
        if os.path.exists(saved_file):
            os.remove(saved_file)
    
    tts.stop()

# Clean up test directory after all tests
@pytest.fixture(scope="session", autouse=True)
def cleanup_tts_cache():
    """Clean up test TTS cache directory after tests."""
    yield
    # Remove test directory if it exists
    if TEST_TTS_DIR.exists():
        for file in TEST_TTS_DIR.glob("*"):
            file.unlink()
        TEST_TTS_DIR.rmdir()
