"""Bridge domain Results into HTTP responses.

Domain services return `Result`; endpoints need a value or an HTTPException.
Keeping that translation in one place stops every endpoint repeating it.
"""

from __future__ import annotations

from typing import Optional, TypeVar

from fastapi import HTTPException

from src.domain.core.contracts import Result

T = TypeVar("T")


def unwrap(result: Result[T], status_code: int = 400) -> T:
    """The result's value, or an HTTPException carrying its errors."""
    if not result.success:
        raise HTTPException(status_code=status_code, detail=result.error_message)
    if result.value is None:
        raise HTTPException(status_code=500, detail="Operation returned no value")
    return result.value


def unwrap_optional(result: Result[Optional[T]], status_code: int = 400) -> Optional[T]:
    """The result's value, allowing None as a legitimate answer."""
    if not result.success:
        raise HTTPException(status_code=status_code, detail=result.error_message)
    return result.value


def require(result: Result[Optional[T]], not_found_detail: str) -> T:
    """The result's value, treating None as a 404."""
    value = unwrap_optional(result)
    if value is None:
        raise HTTPException(status_code=404, detail=not_found_detail)
    return value
