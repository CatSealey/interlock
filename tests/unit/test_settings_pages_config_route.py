"""GET /settings/config returns the static page/tab config.

Regression: the handler shadowed the loader.
"""

import asyncio
import importlib

from src.domain.settings.pages_config import get_pages_config

settings_router = importlib.import_module("src.api.v1.settings.router")


def test_config_handler_returns_the_page_config_dict():
    """Returns the static pages config dict, including the Monitoring page's Dashboard tab."""
    result = asyncio.run(settings_router.get_pages_config())

    assert isinstance(result, dict)
    assert result == get_pages_config()
    assert "7_Monitoring" in result
    assert "Dashboard" in result["7_Monitoring"]["tabs"]
