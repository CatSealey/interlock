import ast
import os
import glob
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

def discover_pages_config() -> Dict[str, Dict[str, Any]]:
    """Scans pages/*.py files and safely extracts PAGE_METADATA using AST without executing Streamlit code."""
    pages_config: Dict[str, Dict[str, Any]] = {}
    page_files = glob.glob("pages/*.py")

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
        except Exception as e:
            logger.warning(f"Could not parse PAGE_METADATA for {page_id}: {str(e)}")

        pages_config[page_id] = metadata

    return pages_config