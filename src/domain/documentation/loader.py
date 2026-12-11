"""Documentation loader service for accessing governance guides and policies"""

import logging

from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class Document:
    """Represents a documentation file"""
    name: str
    path: str
    content: str
    file_type: str
    size: int
    modified: str
    category: str


class DocumentationLoader:
    """Service for loading and accessing documentation from src/domain/documentation"""

    def __init__(self, base_path: Optional[str] = None):
        """
        Initialize documentation loader

        Args:
            base_path: Custom base path for documentation (defaults to src/domain/documentation)
        """
        if base_path:
            self.base_path = Path(base_path)
        else:
            self.base_path = Path(__file__).parent

    def list_documents(self) -> List[Document]:
        """Get all available documents"""
        documents: List[Document] = []

        if not self.base_path.exists():
            return documents

        # Load documents from subdirectories
        for subdir in ['guides', 'compliance', 'policies']:
            subdir_path = self.base_path / subdir

            if subdir_path.exists():
                for file_path in subdir_path.iterdir():
                    if file_path.is_file():
                        doc = self._load_document(file_path, subdir)
                        if doc:
                            documents.append(doc)

        return sorted(documents, key=lambda x: x.name)

    def get_document(self, name: str) -> Optional[Document]:
        """Get a specific document by name"""
        documents = self.list_documents()
        return next((doc for doc in documents if doc.name == name), None)

    def search_documents(self, query: str) -> List[Document]:
        """Search documents by keyword"""
        query_lower = query.lower()
        documents = self.list_documents()

        return [
            doc for doc in documents
            if query_lower in doc.name.lower() or query_lower in doc.content.lower()
        ]

    def get_documents_by_category(self, category: str) -> List[Document]:
        """Get all documents in a category (guides, compliance, policies)"""
        documents = self.list_documents()
        return [doc for doc in documents if doc.category == category]

    def _load_document(self, file_path: Path, category: str) -> Optional[Document]:
        """Load a single document"""
        try:
            file_type = file_path.suffix.lower()
            size = file_path.stat().st_size
            modified = datetime.fromtimestamp(file_path.stat().st_mtime).strftime("%Y-%m-%d %H:%M")

            # Load content based on file type
            if file_type in ['.md', '.txt']:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            elif file_type == '.pdf':
                content = f"[PDF Document] {file_path.name}"
            elif file_type == '.html':
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            else:
                return None

            return Document(
                name=file_path.stem.replace('_', ' ').title(),
                path=str(file_path),
                content=content,
                file_type=file_type,
                size=size,
                modified=modified,
                category=category
            )
        except (OSError, UnicodeDecodeError, ValueError):
            # Filesystem work, not database: a missing, unreadable, or
            # undecodable file means skip this document, not fail the listing.
            # OSError covers not-found/permission/is-a-directory; ValueError
            # covers an mtime the platform cannot represent.
            logger.warning('Skipping unreadable document: %s', file_path, exc_info=True)
            return None
