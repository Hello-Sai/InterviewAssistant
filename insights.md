# Interview Assistant - Development Insights

## Project Setup
- [x] Initialize project structure
- [x] Set up core dependencies
- [x] Implement basic voice interface
  - [x] Speech-to-Text (Vosk)
  - [x] Text-to-Speech (gTTS)
- [ ] Set up document processing
- [ ] Integrate with Ollama
- [ ] Implement ChromaDB integration
- [ ] Add interview logic
- [x] Create test suite
  - [x] Unit tests for audio modules
  - [ ] Integration tests
  - [ ] End-to-end tests

## Dependencies
```bash
# Core dependencies
uv pip install python-dotenv pydub pyaudio pygame gtts vosk moviepy PyPDF2 python-docx langchain

# Development dependencies
uv pip install pytest pytest-cov pytest-mock
```

## Testing

### Running Tests
```bash
# Run all tests with coverage
python run_tests.py

# Run tests without coverage (faster)
python run_tests.py --no-cov

# Run specific test file
pytest tests/test_stt.py -v

# Run with coverage report
pytest --cov=interview_assistant --cov-report=term-missing
```

### Test Structure
- `tests/`
  - `conftest.py` - Shared test fixtures and setup
  - `test_stt.py` - Speech-to-Text tests
  - `test_tts.py` - Text-to-Speech tests

### Test Coverage
Current coverage will be displayed after running tests with the `--cov` flag.

## Development Notes
- Audio processing is handled asynchronously to prevent blocking
- Test audio files are stored in `audio_files/test_*`
- TTS cache is stored in `audio_files/tts_cache`

## Known Issues
- Vosk model needs to be downloaded separately for STT to work
- Audio playback may require additional system dependencies

## Next Steps
1. Implement document processing pipeline
2. Add ChromaDB integration for document storage
3. Create interview question generation logic
4. Add response evaluation system
