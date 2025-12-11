# AI Interview Assistant

A voice-enabled interview assistant that uses Ollama's Mistral 7B for natural conversation and ChromaDB for document storage.

## Features
- Voice-based interview interaction
- Document processing and vector storage
- Real-time speech-to-text and text-to-speech
- Support for multiple document formats
- Extensible architecture

## Setup

1. Install dependencies:
```bash
uv pip install -e ".[dev]"
```

2. Download Vosk model:
```bash
wget https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.22.zip
unzip vosk-model-small-en-us-0.22.zip -d models/
```

3. Set up environment variables (create `.env` file):
```env
VOICE_MODEL_PATH=./models/vosk-model-small-en-us-0.22
CHROMA_DB_PATH=./data/chroma
```

## Running Tests
```bash
uv run pytest tests/
```

## Project Structure
```
.
├── interview_assistant/
│   ├── __init__.py
│   ├── audio/
│   │   ├── __init__.py
│   │   ├── stt.py      # Speech-to-text
│   │   └── tts.py      # Text-to-speech
│   ├── knowledge/
│   │   ├── __init__.py
│   │   ├── processor.py
│   │   └── vector_db.py
│   └── interview/
│       ├── __init__.py
│       ├── engine.py
│       └── prompts.py
├── tests/
│   ├── __init__.py
│   ├── test_audio.py
│   └── test_knowledge.py
├── .env.example
├── pyproject.toml
└── README.md
```