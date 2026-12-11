"""Shared pagination value objects.

Single source of truth for "how many rows to ask for" and "how to tell
whether there's another page" so every monitoring list endpoint composes
the same two rules instead of re-deriving them:

  1. Ask the data source for ``page_size + 1`` rows (see ``fetch_limit``).
  2. If more than ``page_size`` came back, there's a next page; trim the
     extra row before returning (see ``Page.of``).

This avoids a separate ``COUNT(*)`` query per page (double the Snowflake
compute for every list read) while still giving callers a reliable
"has more" signal.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")

DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 200


@dataclass(frozen=True)
class PageRequest:
    """A validated, 1-indexed page request.

    Construct via :meth:`of` rather than the constructor directly so
    callers can't smuggle in a zero/negative page or an oversized page_size.
    """

    page: int = 1
    page_size: int = DEFAULT_PAGE_SIZE

    @classmethod
    def of(cls, page: int = 1, page_size: int = DEFAULT_PAGE_SIZE) -> PageRequest:
        """Build a PageRequest, clamping to sane bounds."""
        return cls(
            page=max(1, page),
            page_size=max(1, min(page_size, MAX_PAGE_SIZE)),
        )

    @property
    def offset(self) -> int:
        """Zero-indexed row offset for this page."""
        return (self.page - 1) * self.page_size

    @property
    def fetch_limit(self) -> int:
        """Rows to request from the data source -- one more than page_size."""
        return self.page_size + 1


@dataclass(frozen=True)
class Page(Generic[T]):
    """One page of results, with a cheap has-more flag (no COUNT query)."""

    items: list[T]
    has_more: bool

    @classmethod
    def of(cls, rows: Sequence[T], page_request: PageRequest | None) -> Page[T]:
        """Build a Page from rows fetched with ``page_request.fetch_limit``.

        If ``page_request`` is None, every row is treated as the whole
        (unpaginated) result -- the default for callers that haven't opted
        into paging, so existing behavior is preserved.
        """
        if page_request is None:
            return cls(items=list(rows), has_more=False)
        has_more = len(rows) > page_request.page_size
        return cls(items=list(rows[: page_request.page_size]), has_more=has_more)
