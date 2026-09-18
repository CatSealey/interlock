"""Provisioning workflow: archetypes, SCIM attribute sync, dry-run DDL, approval."""

from __future__ import annotations

import logging
from dataclasses import replace
from datetime import datetime, timezone
from typing import List, Optional
from uuid import uuid4

from src.domain.core.contracts import AuditLogger, Result
from src.domain.user.archetypes import ArchetypeRegistry
from src.domain.user.governance_contracts import (
    PROVISIONING_STATUS_APPROVED,
    PROVISIONING_STATUS_EXECUTED,
    PROVISIONING_STATUS_FAILED,
    PROVISIONING_STATUS_STAGED,
    DdlPlanDTO,
    DdlStatementDTO,
    ExecutionOutcomeDTO,
    IdentityCollisionDTO,
    ProvisioningArchetypeDTO,
    ProvisioningRequestDTO,
    ProvisioningRequestRepository,
    UserProvisioningGateway,
)
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class ProvisioningService:
    """Orchestrates identity provisioning with dry-run and approval controls."""

    def __init__(
        self,
        gateway: UserProvisioningGateway,
        request_repository: ProvisioningRequestRepository,
        audit_logger: AuditLogger,
        registry: Optional[ArchetypeRegistry] = None,
    ) -> None:
        """Initialize the component."""
        self.gateway = gateway
        self.request_repo = request_repository
        self.audit_logger = audit_logger
        self.registry = registry or ArchetypeRegistry()

    # ------------------------------------------------------------------
    # ARCHETYPES
    # ------------------------------------------------------------------

    def get_archetypes(self) -> Result[List[ProvisioningArchetypeDTO]]:
        """The provisioning templates available to the operator."""
        return Result.ok(self.registry.all())

    # ------------------------------------------------------------------
    # DRY RUN
    # ------------------------------------------------------------------

    def build_plan(self, request: ProvisioningRequestDTO) -> Result[DdlPlanDTO]:
        """Render the exact statements this request would execute."""
        try:
            archetype = self.registry.get(request.identity_type)
            if archetype is None:
                return Result.fail([f"Unknown identity type: {request.identity_type}"])

            blockers = self._validate(request, archetype)
            warnings: List[str] = []

            statements = self.gateway.render_create_user(request, archetype)
            tags = request.scim_attributes.as_tag_map()
            if tags:
                statements.extend(self.gateway.render_attribute_tags(request.user_name, tags))
            else:
                warnings.append(
                    "No IdP attributes supplied - row-level security policies keyed on "
                    "DEPARTMENT, REGION or COST_CENTER will not resolve for this user."
                )

            collisions = self.gateway.find_identity_collisions(request.user_name, request.email)
            for collision in collisions:
                warnings.append(
                    f"Possible duplicate identity '{collision.existing_user_name}' "
                    f"({collision.match_reason})."
                )

            if archetype.requires_dual_approval:
                warnings.append(
                    "This archetype is high risk and requires dual approval before execution."
                )

            return Result.ok(
                DdlPlanDTO(statements=statements, warnings=warnings, blockers=blockers)
            )
        except AppError as e:
            logger.error("Failed to build provisioning plan: %s", e)
            return Result.fail([f"Error building provisioning plan: {e}"])

    def check_collisions(
        self, user_name: str, email: str
    ) -> Result[List[IdentityCollisionDTO]]:
        """Existing identities that may already represent this person."""
        try:
            return Result.ok(self.gateway.find_identity_collisions(user_name, email))
        except AppError as e:
            return Result.fail([f"Error checking identity collisions: {e}"])

    # ------------------------------------------------------------------
    # REQUEST LIFECYCLE
    # ------------------------------------------------------------------

    def stage_request(self, request: ProvisioningRequestDTO) -> Result[ProvisioningRequestDTO]:
        """Persist a request for approval instead of executing it now."""
        try:
            archetype = self.registry.get(request.identity_type)
            if archetype is None:
                return Result.fail([f"Unknown identity type: {request.identity_type}"])

            blockers = self._validate(request, archetype)
            if blockers:
                return Result.fail(blockers)

            staged = replace(
                request,
                request_id=request.request_id or str(uuid4()),
                provisioning_status=PROVISIONING_STATUS_STAGED,
                created_at=request.created_at or self._now(),
            )
            saved = self.request_repo.save(staged)
            self.audit_logger.log_success(
                action="stage_provisioning_request",
                target=saved.user_name,
                details={"identity_type": saved.identity_type, "request_id": saved.request_id},
            )
            return Result.ok(saved)
        except AppError as e:
            return Result.fail([f"Error staging provisioning request: {e}"])

    def get_requests(self) -> Result[List[ProvisioningRequestDTO]]:
        """Every provisioning request, newest first."""
        try:
            requests = self.request_repo.find_all()
            requests.sort(key=lambda r: r.created_at or "", reverse=True)
            return Result.ok(requests)
        except AppError as e:
            return Result.fail([f"Error retrieving provisioning requests: {e}"])

    def approve_request(
        self, request_id: str, approver: str
    ) -> Result[ProvisioningRequestDTO]:
        """Record one approval, promoting the request once quorum is met."""
        try:
            request = self.request_repo.find_by_id(request_id)
            if request is None:
                return Result.fail([f"Provisioning request '{request_id}' not found"])

            archetype = self.registry.require(request.identity_type)
            if approver in request.approvals:
                return Result.fail([f"'{approver}' has already approved this request"])

            approvals = list(request.approvals) + [approver]
            required = 2 if archetype.requires_dual_approval else 1
            status = (
                PROVISIONING_STATUS_APPROVED
                if len(approvals) >= required
                else PROVISIONING_STATUS_STAGED
            )
            saved = self.request_repo.save(
                replace(request, approvals=approvals, provisioning_status=status)
            )
            self.audit_logger.log_success(
                action="approve_provisioning_request",
                target=saved.user_name,
                details={"approver": approver, "status": status},
            )
            return Result.ok(saved)
        except AppError as e:
            return Result.fail([f"Error approving provisioning request: {e}"])

    # ------------------------------------------------------------------
    # EXECUTION
    # ------------------------------------------------------------------

    def provision(self, request: ProvisioningRequestDTO) -> Result[ExecutionOutcomeDTO]:
        """Execute a request immediately, honouring the archetype's approval rule."""
        try:
            archetype = self.registry.get(request.identity_type)
            if archetype is None:
                return Result.fail([f"Unknown identity type: {request.identity_type}"])

            if archetype.requires_dual_approval and len(request.approvals) < 2:
                return Result.fail(
                    [
                        f"'{archetype.label}' requires two approvals before execution "
                        f"({len(request.approvals)} recorded)."
                    ]
                )

            plan_result = self.build_plan(request)
            if not plan_result.success or plan_result.value is None:
                return Result.fail(plan_result.errors or ["Failed to build provisioning plan"])

            plan = plan_result.value
            if plan.blockers:
                return Result.fail(plan.blockers)

            outcome = self.gateway.execute(plan.statements)
            self._record_outcome(request, outcome)

            if not outcome.is_complete:
                return Result.fail(outcome.errors or ["Provisioning failed"])
            return Result.ok(outcome)
        except AppError as e:
            self.audit_logger.log_failure(
                action="provision_user", target=request.user_name, errors=[str(e)]
            )
            return Result.fail([f"Error provisioning user: {e}"])

    def execute_request(self, request_id: str) -> Result[ExecutionOutcomeDTO]:
        """Execute a previously staged and approved request."""
        request = self.request_repo.find_by_id(request_id)
        if request is None:
            return Result.fail([f"Provisioning request '{request_id}' not found"])
        return self.provision(request)

    # ------------------------------------------------------------------
    # INTERNALS
    # ------------------------------------------------------------------

    def _validate(
        self, request: ProvisioningRequestDTO, archetype: ProvisioningArchetypeDTO
    ) -> List[str]:
        """Baseline defaults the specs require before any DDL is emitted."""
        blockers: List[str] = []
        if not request.user_name:
            blockers.append("User name is required")
        if not request.email:
            blockers.append("Email / IdP name is required")
        if not request.default_warehouse:
            blockers.append(
                "Default warehouse is required - users without one fail on their first query"
            )
        if not request.default_role:
            blockers.append("Default role is required")
        if archetype.requires_owner_email and not request.application_owner:
            blockers.append(f"'{archetype.label}' requires a registered application owner email")
        if archetype.requires_owner_email and not request.business_justification:
            blockers.append(f"'{archetype.label}' requires a business justification")
        if archetype.requires_key_pair and not request.rsa_public_key:
            blockers.append(f"'{archetype.label}' requires an RSA public key")
        return blockers

    def _record_outcome(
        self, request: ProvisioningRequestDTO, outcome: ExecutionOutcomeDTO
    ) -> None:
        """Persist the terminal state and write the audit entry."""
        status = (
            PROVISIONING_STATUS_EXECUTED if outcome.is_complete else PROVISIONING_STATUS_FAILED
        )
        try:
            self.request_repo.save(
                replace(
                    request,
                    request_id=request.request_id or str(uuid4()),
                    provisioning_status=status,
                    created_at=request.created_at or self._now(),
                    executed_at=self._now(),
                )
            )
        except AppError as e:  # persistence must not mask the DDL outcome
            # The DDL has already run against the account; failing to record
            # that is a bookkeeping problem, so it is logged and swallowed
            # rather than reported as a failed provisioning.
            logger.warning("Failed to persist provisioning request state: %s", e)

        if outcome.is_complete:
            self.audit_logger.log_success(
                action="provision_user",
                target=request.user_name,
                details={
                    "identity_type": request.identity_type,
                    "statements": len(outcome.executed),
                },
            )
        else:
            self.audit_logger.log_failure(
                action="provision_user",
                target=request.user_name,
                errors=outcome.errors or ["Provisioning failed"],
            )

    @staticmethod
    def _now() -> str:
        """Execute the now operation."""
        return datetime.now(timezone.utc).isoformat()


def build_ddl_statement(statement: str, purpose: str) -> DdlStatementDTO:
    """Small helper so gateways and tests construct statements the same way."""
    return DdlStatementDTO(statement=statement, purpose=purpose)
