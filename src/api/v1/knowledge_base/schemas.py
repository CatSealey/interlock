"""Response models for the Knowledge Base API."""

from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel

ContentType = Literal["markdown", "text", "html", "pdf"]


class DocumentSummary(BaseModel):
    """A document without its body (list / search views)."""

    id: str  # "<category>/<filename>", e.g. "guides/sod_guide_healthcare.md"
    name: str
    category: str
    filename: str
    file_type: str  # file extension including the dot, e.g. ".md"
    content_type: ContentType
    size: int
    modified: str


class DocumentDetail(DocumentSummary):
    """A document with its body.

    ``content`` is raw, UNTRUSTED text. For ``html`` documents the client must
    not inject it into the page DOM; render it in a sandboxed iframe.
    """

    content: str


class SearchResult(DocumentSummary):
    occurrences: int
    preview: str


class SearchResponse(BaseModel):
    query: str
    total: int
    results: List[SearchResult]


class CategorySummary(BaseModel):
    name: str
    document_count: int
    total_size: int


class KnowledgeBaseInfo(BaseModel):
    total_documents: int
    total_size: int
    most_recent: Optional[str] = None
    categories: List[CategorySummary]
    documents: List[DocumentSummary]


class GuideResponse(BaseModel):
    """A per-page guide. The H1 title is split from the body, as the
    Streamlit guide renderer does."""

    id: str
    title: Optional[str] = None
    content: str
