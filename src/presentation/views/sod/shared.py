"""Shared utilities for SoD components"""

from typing import Dict

RISK_LEVELS: Dict[str, str] = {
    "CRITICAL": "Blocks assignment immediately; requires C-level approval",
    "HIGH": "Requires business owner + compliance dual approval",
    "MEDIUM": "Requires compliance review; can be auto-approved with justification",
}
