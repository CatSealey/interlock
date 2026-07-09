"""Column-level security domain models."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class SensitivityLevel(Enum):
    """Sensitivity levels for columns."""
    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"
    CONFIDENTIAL = "CONFIDENTIAL"
    RESTRICTED = "RESTRICTED"


class ColumnPermissionType(Enum):
    """Types of column permissions."""
    ALLOW = "ALLOW"
    MASKED = "MASKED"
    DENY = "DENY"


class MaskingStrategy(Enum):
    """Masking strategies for sensitive columns."""
    PARTIAL_MASK = "PARTIAL_MASK"
    HASH = "HASH"
    REDACT = "REDACT"
    ENCRYPT = "ENCRYPT"


@dataclass(frozen=True)
class CLSColumnDefinition:
    """Definition of a column under column-level security."""
    table_name: str
    column_name: str
    data_type: str
    sensitivity_level: str
    contains_pii: bool = False
