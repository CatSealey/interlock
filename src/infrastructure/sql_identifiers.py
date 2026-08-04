"""Validation for SQL identifiers.

Table and column names are identifiers, not values, so they cannot be bound as
parameters. Anything interpolated into SQL as an identifier must therefore be
validated instead of escaped.
"""

from __future__ import annotations

import re
from typing import Iterable, Sequence

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def validate_identifier(name: str, kind: str = "identifier") -> str:
    """Return name unchanged if it is a plain SQL identifier, else raise."""
    if not isinstance(name, str) or not _IDENTIFIER.match(name):
        raise ValueError(f"Invalid {kind}: {name!r}")
    return name


def validate_identifiers(names: Iterable[str], kind: str = "identifier") -> Sequence[str]:
    """Validate every name in a collection, returning them as a tuple."""
    return tuple(validate_identifier(name, kind) for name in names)
