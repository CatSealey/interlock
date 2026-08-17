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


@dataclass(frozen=True)
class StagedMutation:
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
    def save(self, entity: StagedMutation) -> StagedMutation: ...
    def find_all(self) -> List[StagedMutation]: ...


class MutationService:
    """Persist provider-backed delta requests for a future approval workflow."""

    def __init__(self, repository: MutationRequestRepository) -> None:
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
        except Exception as error:
            return Result.fail([f"Failed to stage mutation: {error}"])

    def list_requests(self) -> Result[List[StagedMutation]]:
        try:
            return Result.ok(self.repository.find_all())
        except Exception as error:
            return Result.fail([f"Failed to load staged mutations: {error}"])
