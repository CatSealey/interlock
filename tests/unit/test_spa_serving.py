"""The API serves the built React app from the same origin, without shadowing API routes."""

import asyncio
from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.routing import APIRoute

from src.api.main import create_app


def _spa_endpoint(monkeypatch, dist):
    """Create the app with FRONTEND_DIST set and return it with the SPA catch-all endpoint, or
    None."""
    monkeypatch.setenv("FRONTEND_DIST", str(dist))
    app = create_app()
    routes = [
        r for r in app.routes if isinstance(r, APIRoute) and r.path == "/{spa_path:path}"
    ]
    return app, (routes[0].endpoint if routes else None)


def _served(endpoint, path):
    """Resolved path of the file served for ``path``."""
    return Path(asyncio.run(endpoint(path)).path).resolve()


def _serve(endpoint, path):
    """Invoke the SPA endpoint for a path and return its response."""
    return asyncio.run(endpoint(path))


def _paths(app):
    """Return the set of route paths registered on the app."""
    return {getattr(r, "path", "") for r in app.routes}


def test_serves_index_asset_and_spa_fallback(tmp_path, monkeypatch):
    """Root serves index.html, an existing asset is served as-is, and unknown client routes fall
    back to index.html."""
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<html>app</html>")
    (tmp_path / "assets" / "app.js").write_text("console.log(1)")
    _, endpoint = _spa_endpoint(monkeypatch, tmp_path)

    assert _served(endpoint, "") == (tmp_path / "index.html").resolve()
    assert _served(endpoint, "assets/app.js") == (tmp_path / "assets" / "app.js").resolve()
    # Client-side route: no such file, so the SPA shell is returned.
    assert _served(endpoint, "rbac/roles") == (tmp_path / "index.html").resolve()


def test_api_routes_registered_before_the_fallback(tmp_path, monkeypatch):
    """The /health and /openapi.json routes precede the SPA catch-all route in routing order."""
    (tmp_path / "index.html").write_text("<html>app</html>")
    app, endpoint = _spa_endpoint(monkeypatch, tmp_path)
    order = [getattr(r, "path", "") for r in app.routes]

    assert "/health" in order and "/openapi.json" in order
    assert order.index("/health") < order.index("/{spa_path:path}")
    assert order.index("/openapi.json") < order.index("/{spa_path:path}")
    assert endpoint is not None


@pytest.mark.parametrize("path", ["api/v1/nope", "docs", "openapi.json", "health"])
def test_reserved_paths_404_not_index(tmp_path, monkeypatch, path):
    """Reserved API/docs/health paths return 404 from the SPA endpoint instead of index.html."""
    (tmp_path / "index.html").write_text("<html>app</html>")
    _, endpoint = _spa_endpoint(monkeypatch, tmp_path)

    with pytest.raises(HTTPException) as exc:
        _serve(endpoint, path)
    assert exc.value.status_code == 404


def test_path_traversal_returns_index_not_outside_file(tmp_path, monkeypatch):
    """A ../ path cannot serve a file outside the dist directory; index.html is returned."""
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text("<html>app</html>")
    (tmp_path / "secret.txt").write_text("secret")
    _, endpoint = _spa_endpoint(monkeypatch, site)

    assert _served(endpoint, "../secret.txt") == (site / "index.html").resolve()


def test_no_build_means_api_only(tmp_path, monkeypatch):
    """With no frontend build present, no SPA catch-all is registered and API routes still exist."""
    app, endpoint = _spa_endpoint(monkeypatch, tmp_path / "missing")

    assert endpoint is None
    assert "/health" in _paths(app)
