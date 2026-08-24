"""Utility functions for discovering and loading page configurations."""

import ast
import glob
import logging
import os
from typing import Any, Dict
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


def _sort_key(filepath: str) -> tuple[int, str]:
    """Helper sort key to order files by their leading integer prefix (e.g., 0, 1, 2, ..., 10)."""
    filename = os.path.basename(filepath)
    prefix = filename.split("_")[0]
    if prefix.isdigit():
        return (int(prefix), filename)
    return (999, filename)


def discover_pages_config() -> Dict[str, Dict[str, Any]]:
    """Scans pages/*.py files in numerical order and safely extracts PAGE_METADATA using AST."""
    pages_config: Dict[str, Dict[str, Any]] = {}

    # Find and sort files numerically (0_..., 1_..., 2_..., 10_...)
    raw_files = glob.glob("pages/*.py")
    page_files = sorted(raw_files, key=_sort_key)

    for filepath in page_files:
        filename = os.path.basename(filepath)
        page_id = filename.replace(".py", "")

        clean_title = page_id.split("_", 1)[-1].replace("_", " ")
        metadata = {"label": clean_title, "tabs": []}

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read(), filename=filepath)

            # Safely evaluate PAGE_METADATA dictionary without executing st.* commands
            for node in tree.body:
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name) and target.id == "PAGE_METADATA":
                            metadata = ast.literal_eval(node.value)
                            break
        except AppError as e:
            logger.warning('Could not parse PAGE_METADATA for %s: %s', page_id, str(e))

        pages_config[page_id] = metadata

    return pages_config
