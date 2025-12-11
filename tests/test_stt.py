import pytest
import os
import wave
import numpy as np
from pathlib import Path
from interview_assistant.audio.stt import SpeechToText
from interview_assistant.config import AUDIO_DIR

# Create test audio directory
TEST_AUDIO_DIR = Path("test_audio")
TEST_AUDIO_DIR.mkdir(exist_ok=True)

def test_speech_to_text_initialization():
    """Test that the SpeechToText class initializes correctly."""
    stt = SpeechToText()
    assert stt is not None
    assert stt.stream is None
    stt.stop_listening()  # Clean up

def test_start_stop_listening():
    """Test starting and stopping the audio stream."""
    stt = SpeechToText()
    try:
        stt.start_listening()
        assert stt.stream is not None
        assert stt.stream.is_active()
    finally:
        stt.stop_listening()
        assert stt.stream is None

def test_save_audio():
    """Test saving audio to a file."""
    stt = SpeechToText()
    test_frames = [b'\x00' * 1024] * 10  # 10 frames of silence
    test_file = TEST_AUDIO_DIR / "test_save.wav"
    
    try:
        stt._save_audio(test_frames, test_file)
        assert test_file.exists()
        
        # Verify the WAV file format
        with wave.open(str(test_file), 'rb') as wf:
            assert wf.getnchannels() == 1  # Mono
            assert wf.getsampwidth() == 2  # 16-bit
            assert wf.getframerate() == 16000  # Sample rate
    finally:
        if test_file.exists():
            test_file.unlink()
        stt.stop_listening()

# Note: The actual speech recognition test would require a real audio sample
# and is more of an integration test than a unit test

def test_recognize_silence():
    """Test that silence is not recognized as speech."""
    stt = SpeechToText()
    silence_file = TEST_AUDIO_DIR / "silence.wav"
    
    # Create a silent WAV file
    sample_rate = 16000
    duration = 1.0  # seconds
    samples = np.zeros(int(sample_rate * duration), dtype=np.int16)
    
    with wave.open(str(silence_file), 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sample_rate)
        wf.writeframes(samples.tobytes())
    
    try:
        result = stt._recognize_audio(silence_file)
        assert result is None or result.strip() == ""
    finally:
        if silence_file.exists():
            silence_file.unlink()
        stt.stop_listening()

# Clean up test directory after all tests
@pytest.fixture(scope="session", autouse=True)
def cleanup_test_files():
    yield
    # Remove test directory if empty
    try:
        TEST_AUDIO_DIR.rmdir()
    except OSError:
        pass  # Directory not empty, leave it
