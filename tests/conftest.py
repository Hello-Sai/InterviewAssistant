import pytest
import shutil
from pathlib import Path

# Test directories
TEST_DIR = Path(__file__).parent
ROOT_DIR = TEST_DIR.parent
DATA_DIR = ROOT_DIR / "data"
AUDIO_DIR = ROOT_DIR / "audio_files"

@pytest.fixture(autouse=True, scope="session")
def setup_test_environment():
    """Set up test environment before tests run."""
    # Create necessary directories
    for directory in [DATA_DIR, AUDIO_DIR]:
        directory.mkdir(exist_ok=True)
    
    yield  # This is where the testing happens
    
    # Cleanup after tests complete
    for directory in [AUDIO_DIR / "test_tts_cache", AUDIO_DIR / "tts_cache"]:
        if directory.exists():
            shutil.rmtree(directory)
    
    # Remove test audio files
    for file in AUDIO_DIR.glob("test_*.wav"):
        file.unlink()
    
    # Remove empty directories
    for directory in [AUDIO_DIR, DATA_DIR]:
        try:
            directory.rmdir()
        except OSError:
            pass  # Directory not empty, leave it

@pytest.fixture
def mock_audio_files(tmp_path):
    """Create mock audio files for testing."""
    test_files = {}
    
    # Create a test WAV file with silence
    silence_file = tmp_path / "silence.wav"
    with open(silence_file, 'wb') as f:
        f.write(b'RIFF$\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01' 
                b'\x00\x80>\x00\x00\x00}\x00\x00\x02\x00\x10\x00data\x00\x00\x00\x00')
    
    test_files['silence'] = silence_file
    
    return test_files
