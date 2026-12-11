#!/usr/bin/env python3
"""Scaffold a new backend feature area following InterLock's layered layout.

Usage:
    python scaffold_backend.py <area_snake_case> <EntityPascalCase> [--dry-run]

Creates domain / application / infrastructure / api / test files with working,
passing starter code and prints the manual wiring steps (container,
dependencies, main.py, control-table spec) it deliberately does not edit.
Never overwrites an existing file. Standard library only.
"""

# ruff: noqa: E501
# pylint: disable=line-too-long
# The TEMPLATES below are verbatim generated code and wiring snippets; wrapping
# them to the line limit would change the output, so line-length checks are disabled here.

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]

TEMPLATES: dict[str, str] = {
    # ------------------------------------------------------------- domain
    "src/domain/__area__/__init__.py": '"""__Area__ domain package."""\n',
    "src/domain/__area__/contracts.py": '''"""__Area__ domain contracts - DTOs and repository Protocols."""

from dataclasses import dataclass
from typing import Protocol

from src.domain.core.contracts import Result


@dataclass(frozen=True)
class __Entity__DTO:
    """DTO for a __entity__ (placeholder fields: replace with the real schema)."""
    item_id: str
    name: str
    description: str | None = None


class __Entity__Repository(Protocol):
    """Repository protocol for persisted __entity__ records."""

    def save(self, entity: __Entity__DTO) -> __Entity__DTO:
        """Persist a __entity__."""
        ...

    def find_all(self) -> list[__Entity__DTO]:
        """Retrieve all __entity__ records."""
        ...

    def find_by_id(self, entity_id: str) -> __Entity__DTO | None:
        """Retrieve one __entity__ by id, or None."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete a __entity__; True if it existed."""
        ...


class __Entity__ServiceProtocol(Protocol):
    """Contract the application layer depends on (not the concrete service)."""

    def list_items(self) -> Result[list[__Entity__DTO]]:
        """Return all __entity__ records."""
        ...

    def get_item(self, item_id: str) -> Result[__Entity__DTO | None]:
        """Return one __entity__ (value is None when it does not exist)."""
        ...
''',
    "src/domain/__area__/validators.py": '''"""Input validation for the __area__ domain."""



def validate_item_id(item_id: str) -> list[str]:
    """Return validation errors for an item id (empty list when valid)."""
    if not item_id or not item_id.strip():
        return ["item_id is required"]
    return []
''',
    "src/domain/__area__/services.py": '''"""__Entity__ domain service: business rules for __area__."""


from src.domain.core.contracts import Result
from src.domain.__area__.contracts import __Entity__DTO, __Entity__Repository
from src.domain.__area__.validators import validate_item_id


class __Entity__Service:
    """Reads (and, once added, mutates) __entity__ records.

    Expected failures are returned as ``Result.fail``; unexpected errors
    propagate as ``AppError`` for the API error boundary to render. Add an
    ``AuditLogger`` dependency when you introduce mutating operations.
    """

    def __init__(self, repository: __Entity__Repository) -> None:
        """Initialize the component."""
        self.repo = repository

    def list_items(self) -> Result[list[__Entity__DTO]]:
        """Return all __entity__ records."""
        return Result.ok(self.repo.find_all())

    def get_item(self, item_id: str) -> Result[__Entity__DTO | None]:
        """Return one __entity__ (value is None when it does not exist)."""
        errors = validate_item_id(item_id)
        if errors:
            return Result.fail(errors)
        return Result.ok(self.repo.find_by_id(item_id))
''',
    # -------------------------------------------------------- application
    "src/application/__area___use_cases.py": '''"""__Area__ use cases: Request/Response dataclasses and thin use-case objects."""
# pylint: disable=too-few-public-methods
# Each use case is a single-command object with one `execute` entry point by
# design (Command pattern).

from dataclasses import dataclass

from src.domain.__area__.contracts import __Entity__DTO, __Entity__ServiceProtocol


@dataclass
class List__Entity__Request:
    """DTO for list request."""


@dataclass
class List__Entity__Response:
    """DTO for list response."""
    success: bool
    items: list[__Entity__DTO] | None = None
    errors: list[str] | None = None


class List__Entity__UseCase:
    """Use case for listing __entity__ records."""

    def __init__(self, service: __Entity__ServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, _request: List__Entity__Request) -> List__Entity__Response:
        """Execute the listing."""
        result = self.service.list_items()
        if result.is_success():
            return List__Entity__Response(success=True, items=result.value)
        return List__Entity__Response(success=False, errors=result.errors)


@dataclass
class Get__Entity__Request:
    """DTO for get request."""
    item_id: str


@dataclass
class Get__Entity__Response:
    """DTO for get response (``item`` is None when not found)."""
    success: bool
    item: __Entity__DTO | None = None
    errors: list[str] | None = None


class Get__Entity__UseCase:
    """Use case for fetching one __entity__."""

    def __init__(self, service: __Entity__ServiceProtocol) -> None:
        """Initialize the component."""
        self.service = service

    def execute(self, request: Get__Entity__Request) -> Get__Entity__Response:
        """Execute the lookup."""
        result = self.service.get_item(request.item_id)
        if result.is_success():
            return Get__Entity__Response(success=True, item=result.value)
        return Get__Entity__Response(success=False, errors=result.errors)
''',
    # ----------------------------------------------------- infrastructure
    "src/infrastructure/__area__/__entity___repository.py": '''"""__Entity__ repository, backed by the JSON control-layer table."""

from typing import Any

from src.domain.__area__.contracts import __Entity__DTO, __Entity__Repository
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol

#: Must match the TableSpec name in control_schema_spec.py.
TABLE_NAME = "__TABLE__"


class __Entity__RepositoryImpl(
    GenericJsonRepository[__Entity__DTO], __Entity__Repository
):
    """Persists __entity__ records as JSON rows."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, TABLE_NAME)

    def _to_dict(self, entity: __Entity__DTO) -> dict[str, Any]:
        """Convert the DTO to a storable dict."""
        return {
            "item_id": entity.item_id,
            "name": entity.name,
            "description": entity.description,
        }

    def _from_dict(self, data: dict[str, Any]) -> __Entity__DTO:
        """Convert a stored dict back to the DTO."""
        return __Entity__DTO(
            item_id=str(data.get("item_id", "")),
            name=str(data.get("name", "")),
            description=data.get("description"),
        )

    def _get_id(self, entity: __Entity__DTO) -> str:
        """Extract the record id."""
        return entity.item_id
''',
    # ---------------------------------------------------------------- api
    "src/api/v1/__area__/__init__.py": '''"""__Area__ API router package."""

from src.api.v1.__area__.router import router

__all__ = ["router"]
''',
    "src/api/v1/__area__/schemas.py": '''"""Pydantic schemas for the __Area__ API."""

from pydantic import BaseModel


class __Entity__Response(BaseModel):
    """A __entity__ record."""

    item_id: str
    name: str
    description: str | None = None
''',
    "src/api/v1/__area__/router.py": '''"""API endpoints for __area__ (thin: delegate to use cases, no try/except)."""

import dataclasses

from fastapi import APIRouter, Depends

from src.api.dependencies import get___area___service
from src.api.v1.__area__.schemas import __Entity__Response
from src.application.__area___use_cases import (
    Get__Entity__Request,
    Get__Entity__UseCase,
    List__Entity__Request,
    List__Entity__UseCase,
)
from src.domain.core.exceptions import OperationFailedError, ResourceNotFoundError
from src.domain.__area__.services import __Entity__Service

router = APIRouter(prefix="/api/v1/__area__", tags=["__area__"])


@router.get("", response_model=list[__Entity__Response])
async def list_items(
    service: __Entity__Service = Depends(get___area___service),
) -> list[__Entity__Response]:
    """Return all __entity__ records."""
    response = List__Entity__UseCase(service).execute(List__Entity__Request())
    if not response.success:
        raise OperationFailedError(", ".join(response.errors or ["Listing failed"]))
    return [__Entity__Response(**dataclasses.asdict(i)) for i in response.items or []]


@router.get("/{item_id}", response_model=__Entity__Response)
async def get_item(
    item_id: str,
    service: __Entity__Service = Depends(get___area___service),
) -> __Entity__Response:
    """Return one __entity__, or 404."""
    use_case = Get__Entity__UseCase(service)
    response = use_case.execute(Get__Entity__Request(item_id=item_id))
    if not response.success:
        raise OperationFailedError(", ".join(response.errors or ["Lookup failed"]))
    if response.item is None:
        raise ResourceNotFoundError(message=f"__Entity__ '{item_id}' not found")
    return __Entity__Response(**dataclasses.asdict(response.item))
''',
    # -------------------------------------------------------------- tests
    "tests/unit/services/test___area___service.py": '''"""Unit tests for the __Entity__ domain service."""

from typing import Any

from src.domain.__area__.contracts import __Entity__DTO
from src.domain.__area__.services import __Entity__Service

ITEM = __Entity__DTO(item_id="1", name="one")


class _FakeRepo:
    """In-memory repository implementing only the methods the service calls."""

    def __init__(self, items: list[__Entity__DTO] | None = None) -> None:
        self.items = items or []

    def find_all(self) -> list[__Entity__DTO]:
        """Return every stored item."""
        return self.items

    def find_by_id(self, entity_id: str) -> __Entity__DTO | None:
        """Return the item with this id, or None."""
        return next((i for i in self.items if i.item_id == entity_id), None)


def _service(items: list[__Entity__DTO] | None = None) -> __Entity__Service:
    """Build the service around the fake repo (typed Any: the fake is deliberately partial)."""
    repo: Any = _FakeRepo(items)
    return __Entity__Service(repo)


def test_list_items_returns_all() -> None:
    """Listing returns every stored item."""
    result = _service([ITEM]).list_items()
    assert result.success
    assert result.value == [ITEM]


def test_get_item_found_and_missing() -> None:
    """A missing id is a successful lookup with no value, not a failure."""
    svc = _service([ITEM])
    assert svc.get_item("1").value == ITEM
    missing = svc.get_item("2")
    assert missing.success and missing.value is None


def test_get_item_rejects_blank_id() -> None:
    """A blank id fails validation before touching the repository."""
    result = _service().get_item("  ")
    assert not result.success
    assert result.errors == ["item_id is required"]
''',
    "tests/unit/use_cases/test___area___use_cases.py": '''"""Unit tests for the __Area__ use cases (service stubbed)."""
# pylint: disable=unused-argument
# The stub mirrors the service signature, so parameters it does not use are intentional.

from typing import Any

from src.application.__area___use_cases import (
    Get__Entity__Request,
    Get__Entity__UseCase,
    List__Entity__Request,
    List__Entity__UseCase,
)
from src.domain.core.contracts import Result
from src.domain.__area__.contracts import __Entity__DTO

ITEM = __Entity__DTO(item_id="1", name="one")


class _StubService:
    """Service stub that succeeds, or fails with ["boom"]."""

    def __init__(self, fail: bool = False) -> None:
        self.fail = fail

    def list_items(self) -> Result[list[__Entity__DTO]]:
        """Return the configured list result."""
        return Result.fail(["boom"]) if self.fail else Result.ok([ITEM])

    def get_item(self, item_id: str) -> Result[__Entity__DTO | None]:
        """Return the configured lookup result."""
        return Result.fail(["boom"]) if self.fail else Result.ok(ITEM)


def _stub(fail: bool = False) -> Any:
    """A stub service typed Any so it can stand in for the service Protocol."""
    return _StubService(fail)


def test_list_success_and_failure() -> None:
    """The use case maps a service Result onto its Response."""
    ok = List__Entity__UseCase(_stub()).execute(List__Entity__Request())
    assert ok.success and ok.items == [ITEM]
    bad = List__Entity__UseCase(_stub(fail=True)).execute(List__Entity__Request())
    assert not bad.success and bad.errors == ["boom"]


def test_get_success_and_failure() -> None:
    """Lookup success carries the item; failure carries the errors."""
    ok = Get__Entity__UseCase(_stub()).execute(Get__Entity__Request("1"))
    assert ok.success and ok.item == ITEM
    bad = Get__Entity__UseCase(_stub(fail=True)).execute(Get__Entity__Request("1"))
    assert not bad.success and bad.errors == ["boom"]
''',
    "tests/unit/api/test___area___router.py": '''"""Unit tests for the __Area__ API router (service stubbed, called directly)."""

import asyncio
import importlib
from typing import Any

import pytest

from src.domain.core.contracts import Result
from src.domain.core.exceptions import OperationFailedError, ResourceNotFoundError
from src.domain.__area__.contracts import __Entity__DTO

r = importlib.import_module("src.api.v1.__area__.router")

ITEM = __Entity__DTO(item_id="1", name="one")


class _StubService:
    """Service stub returning canned Results."""

    def __init__(self, items: list[__Entity__DTO] | None = None, fail: bool = False) -> None:
        self.items = items if items is not None else [ITEM]
        self.fail = fail

    def list_items(self) -> Result[list[__Entity__DTO]]:
        """Return the configured list result."""
        return Result.fail(["boom"]) if self.fail else Result.ok(self.items)

    def get_item(self, item_id: str) -> Result[__Entity__DTO | None]:
        """Return the matching item, None, or a failure."""
        if self.fail:
            return Result.fail(["boom"])
        return Result.ok(next((i for i in self.items if i.item_id == item_id), None))


def _stub(fail: bool = False) -> Any:
    """A stub service typed Any so it can stand in for the concrete service."""
    return _StubService(fail=fail)


def run(coro: Any) -> Any:
    """Run a route coroutine to completion."""
    return asyncio.run(coro)


def test_list_items() -> None:
    """Listing returns the items as response models."""
    body = run(r.list_items(_stub()))
    assert [b.item_id for b in body] == ["1"]


def test_list_items_failure_is_operation_failed() -> None:
    """A failed Result surfaces as an OperationFailedError for the error boundary."""
    with pytest.raises(OperationFailedError):
        run(r.list_items(_stub(fail=True)))


def test_get_item_found_and_404() -> None:
    """A known id returns the item; an unknown id raises ResourceNotFoundError."""
    assert run(r.get_item("1", _stub())).name == "one"
    with pytest.raises(ResourceNotFoundError):
        run(r.get_item("nope", _stub()))
''',
}


def to_pascal(snake: str) -> str:
    """snake_case -> PascalCase."""
    return "".join(part.capitalize() for part in snake.split("_"))


def to_snake(pascal: str) -> str:
    """PascalCase -> snake_case."""
    return re.sub(r"(?<!^)(?=[A-Z])", "_", pascal).lower()


def render(text: str, tokens: dict[str, str]) -> str:
    """Substitute __token__ placeholders (longest first so __Entity__ wins)."""
    for key in sorted(tokens, key=len, reverse=True):
        text = text.replace(key, tokens[key])
    return text


def main() -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("area", help="snake_case area name, e.g. access_reviews")
    parser.add_argument("entity", help="PascalCase entity name, e.g. AccessReview")
    parser.add_argument("--dry-run", action="store_true", help="list files, write nothing")
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z][a-z0-9_]*", args.area):
        parser.error("area must be snake_case, e.g. access_reviews")
    if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", args.entity):
        parser.error("entity must be PascalCase, e.g. AccessReview")

    entity_snake = to_snake(args.entity)
    tokens = {
        "__area__": args.area,
        "__Area__": to_pascal(args.area),
        "__entity__": entity_snake,
        "__Entity__": args.entity,
        "__TABLE__": f"{args.area.upper()}_{entity_snake.upper()}S",
    }

    planned: list[tuple[Path, str]] = []
    skipped: list[Path] = []
    for template_path, body in TEMPLATES.items():
        target = REPO_ROOT / render(template_path, tokens)
        if target.exists():
            skipped.append(target)
            continue
        planned.append((target, render(body, tokens)))

    for target, content in planned:
        rel = target.relative_to(REPO_ROOT)
        print(f"{'would create' if args.dry_run else 'create'}  {rel}")
        if not args.dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
    for target in skipped:
        print(f"skip (exists)  {target.relative_to(REPO_ROOT)}")

    a, e, t = args.area, args.entity, tokens["__TABLE__"]
    repo_cls = f"{e}RepositoryImpl"
    print(f"""
MANUAL WIRING (not auto-edited; insert next to neighbouring entries):

1. src/infrastructure/persistence/control_schema_spec.py - add a TableSpec:
       TableSpec(
           name="{t}",
           columns=(
               ColumnSpec("RECORD_ID", ColumnType.STRING, primary_key=True),
               ColumnSpec("RECORD_DATA", ColumnType.JSON, nullable=False),
               ColumnSpec("CREATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
               ColumnSpec("UPDATED_AT", ColumnType.TIMESTAMP, default=SqlDefault.CURRENT_TIMESTAMP),
           ),
           required_columns=("RECORD_ID", "RECORD_DATA",),
       ),

2. src/api/container.py
       from src.infrastructure.{a}.{entity_snake}_repository import {repo_cls}
       from src.domain.{a}.services import {e}Service
   in Container.__init__ (after self.database_client exists):
       self.{a}_repository = {repo_cls}(self.database_client)
       self.{a}_service = {e}Service(repository=self.{a}_repository)

3. src/api/dependencies.py
       from src.domain.{a}.services import {e}Service
       async def get_{a}_service() -> {e}Service:
           \"\"\"FastAPI dependency for {e}Service\"\"\"
           return get_container().{a}_service

4. src/api/main.py - add `{a}` to `from src.api.v1 import (...)` and
       application.include_router({a}.router)

5. New page/tab? Add it to src/domain/settings/pages_config.py (PAGES_CONFIG).

Then: pytest tests/unit -q -k {a}   &&   ruff check src tests
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
