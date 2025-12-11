import os
import tempfile
from pathlib import Path
from typing import List, Optional, Dict, Any
import uuid

# Document processing dependencies
try:
    from PyPDF2 import PdfReader
    import docx
    from moviepy.editor import VideoFileClip
except ImportError:
    print("Warning: Some document processing dependencies are not installed. Install with:")
    print("uv pip install PyPDF2 python-docx moviepy")

from .models import Document, DocumentType, DocumentChunk
from ..config import CHUNK_SIZE, CHUNK_OVERLAP, AUDIO_DIR

class DocumentProcessor:
    """Process various document types and prepare them for the knowledge base."""
    
    @staticmethod
    def process_file(file_path: str) -> Optional[Document]:
        """Process a file and return a Document object."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
            
        doc_type = DocumentProcessor._get_document_type(path.suffix.lower())
        if not doc_type:
            raise ValueError(f"Unsupported file type: {path.suffix}")
            
        content = DocumentProcessor._extract_text(path, doc_type)
        if not content:
            return None
            
        document = Document(
            id=str(uuid.uuid4()),
            title=path.stem,
            content=content,
            type=doc_type,
            metadata={
                "file_path": str(path.absolute()),
                "file_size": path.stat().st_size,
                "file_modified": path.stat().st_mtime
            }
        )
        
        # Split into chunks
        document.chunks = DocumentProcessor._chunk_content(document)
        return document
    
    @staticmethod
    def _get_document_type(extension: str) -> Optional[DocumentType]:
        """Map file extension to DocumentType."""
        extension = extension.lower()
        if extension in ['.txt', '.md']:
            return DocumentType.TEXT
        elif extension == '.pdf':
            return DocumentType.PDF
        elif extension == '.docx':
            return DocumentType.DOCX
        elif extension in ['.mp4', '.avi', '.mov']:
            return DocumentType.VIDEO
        elif extension in ['.mp3', '.wav']:
            return DocumentType.AUDIO
        return None
    
    @staticmethod
    def _extract_text(path: Path, doc_type: DocumentType) -> str:
        """Extract text from different file types."""
        try:
            if doc_type == DocumentType.TEXT:
                return path.read_text(encoding='utf-8', errors='ignore')
            elif doc_type == DocumentType.PDF:
                return DocumentProcessor._extract_from_pdf(path)
            elif doc_type == DocumentType.DOCX:
                return DocumentProcessor._extract_from_docx(path)
            elif doc_type == DocumentType.VIDEO:
                return DocumentProcessor._extract_from_video(path)
            elif doc_type == DocumentType.AUDIO:
                return DocumentProcessor._extract_from_audio(path)
        except Exception as e:
            print(f"Error extracting text from {path}: {str(e)}")
        return ""
    
    @staticmethod
    def _extract_from_pdf(path: Path) -> str:
        """Extract text from PDF file."""
        with open(path, 'rb') as file:
            reader = PdfReader(file)
            return "\n\n".join(page.extract_text() for page in reader.pages if page.extract_text())
    
    @staticmethod
    def _extract_from_docx(path: Path) -> str:
        """Extract text from DOCX file."""
        doc = docx.Document(path)
        return "\n".join(paragraph.text for paragraph in doc.paragraphs if paragraph.text)
    
    @staticmethod
    def _extract_from_video(path: Path) -> str:
        """Extract audio from video and return placeholder text."""
        # This is a placeholder - actual implementation would use a speech-to-text model
        try:
            # Just extract the audio for now
            audio_path = AUDIO_DIR / f"{path.stem}.wav"
            if not audio_path.exists():
                video = VideoFileClip(str(path))
                video.audio.write_audiofile(str(audio_path))
            return f"[Video file: {path.name}] Audio extracted to {audio_path}"
        except Exception as e:
            return f"[Video processing error: {str(e)}]"
    
    @staticmethod
    def _extract_from_audio(path: Path) -> str:
        """Placeholder for audio transcription."""
        return f"[Audio file: {path.name}] Transcription not implemented"
    
    @staticmethod
    def _chunk_content(document: Document) -> List[DocumentChunk]:
        """Split document content into chunks."""
        if not document.content:
            return []
            
        words = document.content.split()
        chunks = []
        
        for i in range(0, len(words), CHUNK_SIZE - CHUNK_OVERLAP):
            chunk_words = words[i:i + CHUNK_SIZE]
            chunk_text = ' '.join(chunk_words)
            
            chunk = DocumentChunk(
                id=f"{document.id}_chunk_{len(chunks)}",
                document_id=document.id,
                content=chunk_text,
                chunk_index=len(chunks),
                metadata={
                    "chunk_size": len(chunk_words),
                    "start_word": i,
                    "end_word": min(i + CHUNK_SIZE, len(words))
                }
            )
            chunks.append(chunk)
            
        return chunks
