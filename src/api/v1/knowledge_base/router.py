"""Knowledge Base API: documentation browsing, search, info and page guides.

Security model
--------------
* Path traversal: clients never supply a filesystem path. Documents are
  addressed by ``<category>/<filename>`` and resolved by looking that pair up
  in the set of files the loader enumerated from its fixed sub-directories;
  nothing the client sends is ever joined onto a path. Guides are addressed by
  an id restricted to ``[A-Za-z0-9_-]+`` and additionally checked to resolve
  inside the guides directory.
* HTML: document bodies are returned verbatim as data with an explicit
  ``content_type``. The API does not try to sanitise HTML (regex sanitising is
  unsafe); the frontend renders ``html`` documents only inside a sandboxed
  iframe with no permissions (``sandbox=""``) and renders markdown without
  interpreting embedded raw HTML.
* Absolute server paths are never exposed.
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import TypedDict

from fastapi import APIRouter, Depends, Query

from src.api.v1.knowledge_base.schemas import (
    CategorySummary,
    ContentType,
    DocumentDetail,
    DocumentSummary,
    GuideResponse,
    KnowledgeBaseInfo,
    SearchResponse,
    SearchResult,
)
from src.domain.core.exceptions import ResourceNotFoundError
from src.domain.documentation import DocumentationLoader
from src.domain.documentation.loader import Document

router = APIRouter(prefix="/api/v1/knowledge-base", tags=["knowledge-base"])

_GUIDE_ID = re.compile(r"^[A-Za-z0-9_-]{1,100}$")
_PREVIEW_CHARS = 500
_CONTENT_TYPES: dict[str, ContentType] = {
    ".md": "markdown",
    ".txt": "text",
    ".html": "html",
    ".pdf": "pdf",
}


@lru_cache(maxsize=1)
def _loader() -> DocumentationLoader:
    return DocumentationLoader()


def get_documentation_loader() -> DocumentationLoader:
    """FastAPI dependency (override in tests)."""
    return _loader()


class _SummaryFields(TypedDict):
    id: str
    name: str
    category: str
    filename: str
    file_type: str
    content_type: ContentType
    size: int
    modified: str


def _summary_fields(doc: Document) -> _SummaryFields:
    path = Path(doc.path)
    return {
        "id": f"{doc.category}/{path.name}",
        "name": doc.name,
        "category": doc.category,
        "filename": path.name,
        "file_type": doc.file_type,
        "content_type": _CONTENT_TYPES.get(doc.file_type, "text"),
        "size": doc.size,
        "modified": doc.modified,
    }


def _summary(doc: Document) -> DocumentSummary:
    return DocumentSummary(**_summary_fields(doc))


@router.get("/documents", response_model=list[DocumentSummary])
async def list_documents(
    category: str | None = Query(None, max_length=50),
    loader: DocumentationLoader = Depends(get_documentation_loader),
) -> list[DocumentSummary]:
    """All documents, optionally filtered by category."""
    docs = loader.list_documents()
    if category:
        docs = [d for d in docs if d.category == category]
    return [_summary(d) for d in docs]


def _categories(docs: list[Document]) -> list[CategorySummary]:
    grouped: dict[str, list[Document]] = {}
    for d in docs:
        grouped.setdefault(d.category, []).append(d)
    return [
        CategorySummary(name=n, document_count=len(g), total_size=sum(d.size for d in g))
        for n, g in sorted(grouped.items())
    ]


@router.get("/categories", response_model=list[CategorySummary])
async def list_categories(
    loader: DocumentationLoader = Depends(get_documentation_loader),
) -> list[CategorySummary]:
    """List document categories with counts and total sizes."""
    return _categories(loader.list_documents())


@router.get("/documents/{category}/{filename}", response_model=DocumentDetail)
async def get_document(
    category: str,
    filename: str,
    loader: DocumentationLoader = Depends(get_documentation_loader),
) -> DocumentDetail:
    """One document with its body. Looked up by allow-list, never by path."""
    wanted = f"{category}/{filename}"
    for doc in loader.list_documents():
        if f"{doc.category}/{Path(doc.path).name}" == wanted:
            return DocumentDetail(**_summary_fields(doc), content=doc.content)
    raise ResourceNotFoundError("Document not found")


@router.get("/search", response_model=SearchResponse)
async def search_documents(
    q: str = Query(..., min_length=1, max_length=200),
    loader: DocumentationLoader = Depends(get_documentation_loader),
) -> SearchResponse:
    """Case-insensitive keyword search over names and content, ranked by
    occurrence count."""
    needle = q.strip().lower()
    hits = []
    for doc in loader.list_documents():
        if needle and (needle in doc.name.lower() or needle in doc.content.lower()):
            hits.append((doc, doc.content.lower().count(needle)))
    hits.sort(key=lambda h: h[1], reverse=True)
    results = []
    for doc, count in hits:
        preview = doc.content[:_PREVIEW_CHARS]
        if len(doc.content) > _PREVIEW_CHARS:
            preview += "..."
        results.append(SearchResult(**_summary_fields(doc), occurrences=count, preview=preview))
    return SearchResponse(query=q, total=len(results), results=results)


@router.get("/info", response_model=KnowledgeBaseInfo)
async def get_info(
    loader: DocumentationLoader = Depends(get_documentation_loader),
) -> KnowledgeBaseInfo:
    """Return overall knowledge base statistics, categories and document summaries."""
    docs = loader.list_documents()
    return KnowledgeBaseInfo(
        total_documents=len(docs),
        total_size=sum(d.size for d in docs),
        most_recent=max((d.modified for d in docs), default=None),
        categories=_categories(docs),
        documents=[_summary(d) for d in docs],
    )


@router.get("/guides/{guide_id}", response_model=GuideResponse)
async def get_guide(
    guide_id: str,
    loader: DocumentationLoader = Depends(get_documentation_loader),
) -> GuideResponse:
    """A per-page guide (guides/<guide_id>.md) with its H1 split out."""
    if not _GUIDE_ID.match(guide_id):
        raise ResourceNotFoundError("Guide not found")
    guides_dir = (loader.base_path / "guides").resolve()
    path = (guides_dir / f"{guide_id}.md").resolve()
    if path.parent != guides_dir or not path.is_file():
        raise ResourceNotFoundError("Guide not found")
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise ResourceNotFoundError("Guide not found") from None
    title: str | None = None
    lines = content.split("\n")
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
        content = "\n".join(lines[1:])
    return GuideResponse(id=guide_id, title=title, content=content)
