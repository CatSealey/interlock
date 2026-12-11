"""Shared pagination wiring for FastAPI monitoring routes.

One dependency + one header-setter, reused by every paginated list route
instead of each router parsing/validating page/page_size itself.
"""

from fastapi import Query, Response

from src.domain.core.pagination import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE

HAS_MORE_HEADER = "X-Has-More"


class PageParams:
    """FastAPI dependency: validated page/page_size query params.

    Kept as plain ints (not a PageRequest) at the API boundary so FastAPI
    can generate correct OpenAPI docs/validation; the application layer
    builds the domain PageRequest from these.
    """

    def __init__(
        self,
        page: int = Query(1, ge=1, description="1-indexed page number"),
        page_size: int = Query(
            DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE, description="Rows per page"
        ),
    ) -> None:
        """Initialize the component."""
        self.page = page
        self.page_size = page_size


def set_has_more_header(response: Response, has_more: bool) -> None:
    """Surface the next-page signal via a response header.

    Keeps every route's JSON body a plain ``List[DTO]`` (its existing,
    typed ``response_model``) instead of introducing a wrapper envelope
    that every frontend caller of these endpoints would need to unwrap.
    """
    response.headers[HAS_MORE_HEADER] = "true" if has_more else "false"
