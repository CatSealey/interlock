"""Tests for the Knowledge Base API handlers.

Handlers are invoked directly (the Starlette TestClient needs an HTTP client
package that is not installed in this environment).
"""

import asyncio
import importlib

import pytest

from src.domain.core.exceptions import ResourceNotFoundError
from src.domain.documentation import DocumentationLoader

kb = importlib.import_module("src.api.v1.knowledge_base.router")


def run(coro):
    """Runs a coroutine to completion with asyncio."""
    return asyncio.run(coro)


@pytest.fixture
def loader(tmp_path):
    """Builds a DocumentationLoader over a temp docs tree, including an uncategorised file."""
    (tmp_path / "guides").mkdir()
    (tmp_path / "compliance").mkdir()
    (tmp_path / "guides" / "rbac_guide.md").write_text(
        "# RBAC Guide\nroles and RBAC", encoding="utf-8"
    )
    (tmp_path / "guides" / "other.md").write_text("nothing", encoding="utf-8")
    (tmp_path / "compliance" / "stmt.html").write_text(
        "<script>alert(1)</script>", encoding="utf-8"
    )
    (tmp_path / "secret.md").write_text("top secret", encoding="utf-8")
    return DocumentationLoader(str(tmp_path))


def test_list_and_category_filter(loader):
    """Lists docs without exposing file paths, and filters them by category."""
    docs = run(kb.list_documents(None, loader))
    assert {d.id for d in docs} == {
        "guides/rbac_guide.md",
        "guides/other.md",
        "compliance/stmt.html",
    }
    assert not hasattr(docs[0], "path")
    assert len(run(kb.list_documents("guides", loader))) == 2


def test_categories(loader):
    """Lists each category with its document count."""
    cats = run(kb.list_categories(loader))
    assert {c.name: c.document_count for c in cats} == {"compliance": 1, "guides": 2}


def test_get_document_html_served_as_data(loader):
    """Returns HTML as content with type html, without stripping the script tag."""
    doc = run(kb.get_document("compliance", "stmt.html", loader))
    assert doc.content_type == "html"
    assert "<script>" in doc.content


@pytest.mark.parametrize("cat,name", [
    ("guides", "nope.md"), ("guides", "../secret.md"), ("..", "secret.md"), ("", "secret.md")])
def test_get_document_not_found_and_traversal(loader, cat, name):
    """Raises not-found for missing documents and for path-traversal or empty categories."""
    with pytest.raises(ResourceNotFoundError):
        run(kb.get_document(cat, name, loader))


def test_search_ranked(loader):
    """Finds the matching document and reports multiple occurrences of the term."""
    res = run(kb.search_documents("rbac", loader))
    assert res.total == 1
    assert res.results[0].occurrences >= 2


def test_info(loader):
    """Reports the total document count and a most-recent entry."""
    info = run(kb.get_info(loader))
    assert info.total_documents == 3
    assert info.most_recent


def test_guide_splits_title(loader):
    """Separates a guide's heading into the title and leaves the body as content."""
    g = run(kb.get_guide("rbac_guide", loader))
    assert g.title == "RBAC Guide"
    assert g.content.startswith("roles")


@pytest.mark.parametrize("gid", ["missing", "../secret", "..", "a.b", "a/b"])
def test_guide_rejects_bad_ids(loader, gid):
    """Raises not-found for missing guide ids and ids with traversal or separators."""
    with pytest.raises(ResourceNotFoundError):
        run(kb.get_guide(gid, loader))
