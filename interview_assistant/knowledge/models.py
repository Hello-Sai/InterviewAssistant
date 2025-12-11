from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class DocumentType(str, Enum):
    TEXT = "text"
    PDF = "pdf"
    VIDEO = "video"
    AUDIO = "audio"
    DOCX = "docx"

class DocumentChunk(BaseModel):
    id: str
    document_id: str
    content: str
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    chunk_index: int

class Document(BaseModel):
    id: str
    title: str
    content: Optional[str] = None
    type: DocumentType
    chunks: List[DocumentChunk] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class KnowledgeBase:
    def __init__(self):
        self.documents: Dict[str, Document] = {}
        
    def add_document(self, document: Document) -> str:
        """Add a document to the knowledge base."""
        self.documents[document.id] = document
        return document.id
    
    def get_document(self, document_id: str) -> Optional[Document]:
        """Retrieve a document by ID."""
        return self.documents.get(document_id)
    
    def search(self, query: str, top_k: int = 5) -> List[DocumentChunk]:
        """Search for relevant document chunks based on a query."""
        # This will be implemented with vector search later
        return []
