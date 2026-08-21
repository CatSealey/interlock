"""Staged RBAC mutation workflow.

Requests are persisted before approval integration is configured. They are never
executed by this service; an identity-backed approval executor is required.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List, Protocol
from uuid import uuid4

from src.domain.core.contracts import Result
from src.domain.core.exceptions import AppError


@dataclass(frozen=True)
class StagedMutation:
    """Immutable record of a staged RBAC mutation request."""
    request_id: str
    role_name: str
    object_type: str
    object_name: str
    grants_to_add: List[str]
    grants_to_revoke: List[str]
    requested_by: str
    status: str
    created_at: str


class MutationRequestRepository(Protocol):
    """Persistence contract for staged RBAC mutation requests."""
    def save(self, entity: StagedMutation) -> StagedMutation:
        """Execute the save operation."""
        ...
    def find_all(self) -> List[StagedMutation]:
        """Execute the find all operation."""
        ...


class MutationService:
    """Persist provider-backed delta requests for a future approval workflow."""

    def __init__(self, repository: MutationRequestRepository) -> None:
        """Initialize the component."""
        self.repository = repository

    def stage(
        self,
        role_name: str,
        object_type: str,
        object_name: str,
        grants_to_add: List[str],
        grants_to_revoke: List[str],
        requested_by: str = "UNCONFIGURED_IDENTITY",
    ) -> Result[StagedMutation]:
        """Execute the stage operation."""
        if not role_name or not object_type or not object_name:
            return Result.fail(["Role, object type, and object name are required"])
        if not grants_to_add and not grants_to_revoke:
            return Result.fail(["A staged mutation requires at least one change"])

        mutation = StagedMutation(
            request_id=str(uuid4()),
            role_name=role_name,
            object_type=object_type,
            object_name=object_name,
            grants_to_add=grants_to_add,
            grants_to_revoke=grants_to_revoke,
            requested_by=requested_by,
            status="PENDING_APPROVAL",
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        try:
            return Result.ok(self.repository.save(mutation))
        except AppError as error:
            return Result.fail([f"Failed to stage mutation: {error}"])

    def list_requests(self) -> Result[List[StagedMutation]]:
        """Return list requests."""
        try:
            return Result.ok(self.repository.find_all())
        except AppError as error:
            return Result.fail([f"Failed to load staged mutations: {error}"])
