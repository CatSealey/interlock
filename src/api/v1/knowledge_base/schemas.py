"""Response models for the Knowledge Base API."""

from __future__ import annotations

from typing import Literal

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
    """A document summary with its match count and a content preview."""
    occurrences: int
    preview: str


class SearchResponse(BaseModel):
    """Knowledge base search results for a query."""
    query: str
    total: int
    results: list[SearchResult]


class CategorySummary(BaseModel):
    """Document count and total size for one category."""
    name: str
    document_count: int
    total_size: int


class KnowledgeBaseInfo(BaseModel):
    """Overall knowledge base statistics with categories and document summaries."""
    total_documents: int
    total_size: int
    most_recent: str | None = None
    categories: list[CategorySummary]
    documents: list[DocumentSummary]


class GuideResponse(BaseModel):
    """A per-page guide. The H1 title is split from the body."""

    id: str
    title: str | None = None
    content: str
