"""Three-stage offboarding: soft-lock, ownership reassignment, hard purge."""

from __future__ import annotations

import logging
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Sequence
from uuid import uuid4

from src.domain.core.contracts import AuditLogger, Result
from src.domain.user.governance_contracts import (
    DEFAULT_GRACE_PERIOD_DAYS,
    OFFBOARDING_STAGE_PENDING,
    OFFBOARDING_STAGE_PURGED,
    OFFBOARDING_STAGE_REASSIGNED,
    OFFBOARDING_STAGE_SOFT_LOCKED,
    STEP_DROP_IDENTITY,
    STEP_REASSIGN_OBJECTS,
    STEP_REVOKE_ROLES,
    STEP_SOFT_LOCK,
    STEP_STATUS_COMPLETED,
    STEP_STATUS_FAILED,
    STEP_STATUS_LOCKED,
    STEP_STATUS_PENDING,
    ActiveSessionDTO,
    DdlPlanDTO,
    DdlStatementDTO,
    ExecutionOutcomeDTO,
    OffboardingCaseDTO,
    OffboardingCaseRepository,
    OffboardingCertificateDTO,
    OffboardingStepDTO,
    OwnedObjectDTO,
    UserLifecycleGateway,
)
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)

STEP_LABELS: Dict[str, str] = {
    STEP_SOFT_LOCK: "Soft-lock user and abort active sessions",
    STEP_REVOKE_ROLES: "Revoke all granted roles",
    STEP_REASSIGN_OBJECTS: "Reassign owned database objects",
    STEP_DROP_IDENTITY: "Drop identity after the grace period",
}

STEP_ORDER = (STEP_SOFT_LOCK, STEP_REVOKE_ROLES, STEP_REASSIGN_OBJECTS, STEP_DROP_IDENTITY)


class OffboardingLifecycleService:
    """Drives the staged offboarding pipeline and its audit evidence."""

    def __init__(
        self,
        gateway: UserLifecycleGateway,
        case_repository: OffboardingCaseRepository,
        audit_logger: AuditLogger,
        grace_period_days: int = DEFAULT_GRACE_PERIOD_DAYS,
    ) -> None:
        """Initialize the component."""
        self.gateway = gateway
        self.case_repo = case_repository
        self.audit_logger = audit_logger
        self.grace_period_days = grace_period_days

    # ------------------------------------------------------------------
    # CASE LIFECYCLE
    # ------------------------------------------------------------------

    def open_case(
        self,
        user_name: str,
        reason: Optional[str] = None,
        idp_deactivated_at: Optional[str] = None,
        reassignment_target_role: Optional[str] = None,
        is_shared_service_account: bool = False,
        application_owner: Optional[str] = None,
    ) -> Result[OffboardingCaseDTO]:
        """Create (or refresh) the offboarding case for a user."""
        try:
            existing = self.case_repo.find_by_user(user_name)
            owned = self._scan_owned_objects(user_name, reassignment_target_role)
            case = OffboardingCaseDTO(
                case_id=existing.case_id if existing else str(uuid4()),
                user_name=user_name,
                stage=existing.stage if existing else OFFBOARDING_STAGE_PENDING,
                reason=reason or (existing.reason if existing else None),
                idp_deactivated_at=idp_deactivated_at
                or (existing.idp_deactivated_at if existing else None),
                created_at=existing.created_at if existing else self._now(),
                updated_at=self._now(),
                grace_period_expires_at=(
                    existing.grace_period_expires_at if existing else None
                ),
                reassignment_target_role=reassignment_target_role
                or (existing.reassignment_target_role if existing else None),
                is_shared_service_account=is_shared_service_account,
                application_owner=application_owner,
                steps=existing.steps if existing and existing.steps else self._initial_steps(),
                owned_objects=owned,
                revoked_roles=existing.revoked_roles if existing else [],
                aborted_sessions=existing.aborted_sessions if existing else [],
            )
            saved = self.case_repo.save(case)
            return Result.ok(saved)
        except AppError as e:
            logger.error("Failed to open offboarding case: %s", e)
            return Result.fail([f"Error opening offboarding case: {e}"])

    def get_case(self, user_name: str) -> Result[Optional[OffboardingCaseDTO]]:
        """The current case for a user, if one exists."""
        try:
            return Result.ok(self.case_repo.find_by_user(user_name))
        except AppError as e:
            return Result.fail([f"Error retrieving offboarding case: {e}"])

    def get_queue(self) -> Result[List[OffboardingCaseDTO]]:
        """Every open case, newest first."""
        try:
            cases = [c for c in self.case_repo.find_all() if c.stage != OFFBOARDING_STAGE_PURGED]
            cases.sort(key=lambda c: c.created_at or "", reverse=True)
            return Result.ok(cases)
        except AppError as e:
            return Result.fail([f"Error retrieving offboarding queue: {e}"])

    def get_owned_objects(self, user_name: str) -> Result[List[OwnedObjectDTO]]:
        """Objects owned by the user that block a clean drop."""
        try:
            return Result.ok(self.gateway.list_owned_objects(user_name))
        except AppError as e:
            return Result.fail([f"Error scanning owned objects: {e}"])

    # ------------------------------------------------------------------
    # DRY RUN
    # ------------------------------------------------------------------

    def build_step_plan(self, user_name: str, step_id: str) -> Result[DdlPlanDTO]:
        """Render the statements a single step would execute."""
        try:
            case = self.case_repo.find_by_user(user_name)
            if case is None:
                return Result.fail([f"No offboarding case open for '{user_name}'"])
            return Result.ok(self._plan_for_step(case, step_id))
        except AppError as e:
            return Result.fail([f"Error building offboarding plan: {e}"])

    # ------------------------------------------------------------------
    # EXECUTION
    # ------------------------------------------------------------------

    def execute_step(self, user_name: str, step_id: str) -> Result[OffboardingCaseDTO]:
        """Execute one lifecycle step and advance the case."""
        try:
            case = self.case_repo.find_by_user(user_name)
            if case is None:
                return Result.fail([f"No offboarding case open for '{user_name}'"])

            blockers = self._step_blockers(case, step_id)
            if blockers:
                return Result.fail(blockers)

            plan = self._plan_for_step(case, step_id)
            if plan.blockers:
                return Result.fail(plan.blockers)

            outcome = (
                self.gateway.execute(plan.statements)
                if plan.statements
                else ExecutionOutcomeDTO()
            )
            updated = self._apply_outcome(case, step_id, outcome)
            saved = self.case_repo.save(updated)

            if outcome.is_complete:
                self.audit_logger.log_success(
                    action=f"offboarding_{step_id.lower()}",
                    target=user_name,
                    details={"stage": saved.stage, "statements": len(outcome.executed)},
                )
                return Result.ok(saved)

            self.audit_logger.log_failure(
                action=f"offboarding_{step_id.lower()}",
                target=user_name,
                errors=outcome.errors or ["Step failed"],
            )
            return Result.fail(outcome.errors or [f"Step '{step_id}' failed"])
        except AppError as e:
            return Result.fail([f"Error executing offboarding step: {e}"])

    def execute_pipeline(self, user_name: str) -> Result[OffboardingCaseDTO]:
        """Run every currently permitted step in order."""
        try:
            case = self.case_repo.find_by_user(user_name)
            if case is None:
                return Result.fail([f"No offboarding case open for '{user_name}'"])

            errors: List[str] = []
            for step_id in STEP_ORDER:
                if self._step_blockers(case, step_id):
                    continue
                result = self.execute_step(user_name, step_id)
                if not result.success:
                    errors.extend(result.errors or [])
                    break
                if result.value is not None:
                    case = result.value

            if errors:
                return Result.fail(errors)
            return Result.ok(case)
        except AppError as e:
            return Result.fail([f"Error executing offboarding pipeline: {e}"])

    def set_reassignment_target(
        self, user_name: str, target_role: str
    ) -> Result[OffboardingCaseDTO]:
        """Nominate the role that inherits the user's objects."""
        try:
            case = self.case_repo.find_by_user(user_name)
            if case is None:
                return Result.fail([f"No offboarding case open for '{user_name}'"])
            objects = [
                replace(o, target_owner_role=o.target_owner_role or target_role)
                for o in case.owned_objects
            ]
            saved = self.case_repo.save(
                replace(
                    case,
                    reassignment_target_role=target_role,
                    owned_objects=objects,
                    updated_at=self._now(),
                )
            )
            return Result.ok(saved)
        except AppError as e:
            return Result.fail([f"Error setting reassignment target: {e}"])

    # ------------------------------------------------------------------
    # EVIDENCE
    # ------------------------------------------------------------------

    def generate_certificate(self, user_name: str) -> Result[OffboardingCertificateDTO]:
        """Auditor-ready evidence for the offboarding performed so far."""
        try:
            case = self.case_repo.find_by_user(user_name)
            if case is None:
                return Result.fail([f"No offboarding case open for '{user_name}'"])
            certificate = OffboardingCertificateDTO(
                case_id=case.case_id,
                user_name=case.user_name,
                stage=case.stage,
                generated_at=self._now(),
                reason=case.reason,
                idp_deactivated_at=case.idp_deactivated_at,
                grace_period_expires_at=case.grace_period_expires_at,
                steps=case.steps,
                revoked_roles=case.revoked_roles,
                reassigned_objects=[
                    o
                    for o in case.owned_objects
                    if o.reassignment_status == STEP_STATUS_COMPLETED
                ],
                aborted_sessions=case.aborted_sessions,
            )
            self.audit_logger.log_success(
                action="export_offboarding_certificate",
                target=user_name,
                details={"stage": case.stage},
            )
            return Result.ok(certificate)
        except AppError as e:
            return Result.fail([f"Error generating offboarding certificate: {e}"])

    # ------------------------------------------------------------------
    # INTERNALS
    # ------------------------------------------------------------------

    def _initial_steps(self) -> List[OffboardingStepDTO]:
        """A fresh pipeline with the purge step locked."""
        return [
            OffboardingStepDTO(
                step_id=step_id,
                label=STEP_LABELS[step_id],
                status=(
                    STEP_STATUS_LOCKED
                    if step_id == STEP_DROP_IDENTITY
                    else STEP_STATUS_PENDING
                ),
            )
            for step_id in STEP_ORDER
        ]

    def _scan_owned_objects(
        self, user_name: str, target_role: Optional[str]
    ) -> List[OwnedObjectDTO]:
        """Owned objects, pre-populated with the nominated target role."""
        try:
            objects = self.gateway.list_owned_objects(user_name)
        except AppError as e:
            logger.warning("Owned-object scan failed for %s: %s", user_name, e)
            return []
        if not target_role:
            return objects
        return [
            replace(o, target_owner_role=o.target_owner_role or target_role)
            for o in objects
        ]

    def _plan_for_step(self, case: OffboardingCaseDTO, step_id: str) -> DdlPlanDTO:
        """Statements plus blockers for one step of the pipeline."""
        statements: List[DdlStatementDTO] = []
        warnings: List[str] = []
        blockers = self._step_blockers(case, step_id)

        if step_id == STEP_SOFT_LOCK:
            statements.extend(self.gateway.render_soft_lock(case.user_name))
            sessions = self._active_sessions(case.user_name)
            if sessions:
                statements.extend(self.gateway.render_abort_sessions(sessions))
            else:
                warnings.append("No active sessions found to abort.")
        elif step_id == STEP_REVOKE_ROLES:
            roles = self.gateway.list_granted_roles(case.user_name)
            if roles:
                statements.extend(self.gateway.render_revoke_roles(case.user_name, roles))
            else:
                warnings.append("User holds no granted roles.")
        elif step_id == STEP_REASSIGN_OBJECTS:
            unassigned = [o for o in case.owned_objects if not o.target_owner_role]
            if unassigned:
                blockers.append(
                    "Every owned object needs a target owner role: "
                    + ", ".join(o.object_name for o in unassigned)
                )
            pending = [
                o
                for o in case.owned_objects
                if o.target_owner_role and o.reassignment_status != STEP_STATUS_COMPLETED
            ]
            if pending:
                statements.extend(self.gateway.render_transfer_ownership(pending))
            else:
                warnings.append("No owned objects pending reassignment.")
        elif step_id == STEP_DROP_IDENTITY:
            statements.extend(self.gateway.render_drop_user(case.user_name))
        else:
            blockers.append(f"Unknown offboarding step: {step_id}")

        return DdlPlanDTO(statements=statements, warnings=warnings, blockers=blockers)

    def _step_blockers(self, case: OffboardingCaseDTO, step_id: str) -> List[str]:
        """Why a step cannot run yet: ordering, grace period, shared accounts."""
        blockers: List[str] = []
        statuses = {s.step_id: s.status for s in case.steps}

        if statuses.get(step_id) == STEP_STATUS_COMPLETED:
            blockers.append(f"Step '{step_id}' has already completed")
            return blockers

        index = STEP_ORDER.index(step_id) if step_id in STEP_ORDER else -1
        for earlier in STEP_ORDER[:index]:
            if statuses.get(earlier) != STEP_STATUS_COMPLETED:
                blockers.append(
                    f"'{STEP_LABELS[earlier]}' must complete before '{STEP_LABELS[step_id]}'"
                )

        if step_id == STEP_DROP_IDENTITY:
            if case.is_shared_service_account:
                blockers.append(
                    "Hard purge is blocked: this account is registered as a shared "
                    "service account. The application owner must confirm decommissioning."
                )
            remaining = self._grace_days_remaining(case)
            if remaining is None:
                blockers.append("Grace period has not started - soft-lock the user first")
            elif remaining > 0:
                blockers.append(
                    f"Grace period active - {remaining} day(s) remaining before hard purge"
                )
        return blockers

    def _apply_outcome(
        self, case: OffboardingCaseDTO, step_id: str, outcome: ExecutionOutcomeDTO
    ) -> OffboardingCaseDTO:
        """Fold a step's result back into the case record."""
        status = STEP_STATUS_COMPLETED if outcome.is_complete else STEP_STATUS_FAILED
        steps: List[OffboardingStepDTO] = []
        for step in case.steps:
            if step.step_id != step_id:
                steps.append(step)
                continue
            steps.append(
                replace(
                    step,
                    status=status,
                    executed_at=self._now(),
                    error="; ".join(outcome.errors) if outcome.errors else None,
                )
            )

        updated = replace(case, steps=steps, updated_at=self._now())
        if not outcome.is_complete:
            return updated

        if step_id == STEP_SOFT_LOCK:
            grace_expiry = (
                datetime.now(timezone.utc) + timedelta(days=self.grace_period_days)
            ).isoformat()
            sessions = [s.session_id for s in self._active_sessions(case.user_name)]
            updated = replace(
                updated,
                stage=OFFBOARDING_STAGE_SOFT_LOCKED,
                grace_period_expires_at=grace_expiry,
                aborted_sessions=sorted(set(case.aborted_sessions) | set(sessions)),
                steps=self._unlock_purge_step(steps),
            )
        elif step_id == STEP_REVOKE_ROLES:
            updated = replace(
                updated,
                revoked_roles=sorted(
                    set(case.revoked_roles) | set(self._roles_from(outcome))
                ),
            )
        elif step_id == STEP_REASSIGN_OBJECTS:
            updated = replace(
                updated,
                stage=OFFBOARDING_STAGE_REASSIGNED,
                owned_objects=[
                    replace(o, reassignment_status=STEP_STATUS_COMPLETED)
                    if o.target_owner_role
                    else o
                    for o in case.owned_objects
                ],
            )
        elif step_id == STEP_DROP_IDENTITY:
            updated = replace(updated, stage=OFFBOARDING_STAGE_PURGED)
        return updated

    def _unlock_purge_step(
        self, steps: Sequence[OffboardingStepDTO]
    ) -> List[OffboardingStepDTO]:
        """Move the purge step from LOCKED to PENDING once the clock starts."""
        return [
            replace(step, status=STEP_STATUS_PENDING)
            if step.step_id == STEP_DROP_IDENTITY and step.status == STEP_STATUS_LOCKED
            else step
            for step in steps
        ]

    def _roles_from(self, outcome: ExecutionOutcomeDTO) -> List[str]:
        """Role names recovered from executed revoke statements."""
        roles: List[str] = []
        for statement in outcome.executed:
            tokens = statement.replace('"', "").split()
            if len(tokens) >= 3 and tokens[0].upper() == "REVOKE":
                roles.append(tokens[2])
        return roles

    def _active_sessions(self, user_name: str) -> List[ActiveSessionDTO]:
        """Open sessions for the user; an unavailable view is not fatal."""
        try:
            return self.gateway.list_active_sessions(user_name)
        except AppError as e:
            logger.warning("Session lookup failed for %s: %s", user_name, e)
            return []

    def _grace_days_remaining(self, case: OffboardingCaseDTO) -> Optional[int]:
        """Days left before a hard purge is permitted."""
        if not case.grace_period_expires_at:
            return None
        try:
            expires = datetime.fromisoformat(
                case.grace_period_expires_at.replace("Z", "+00:00")
            )
        except ValueError:
            return None
        if not expires.tzinfo:
            expires = expires.replace(tzinfo=timezone.utc)
        return max(0, (expires - datetime.now(timezone.utc)).days)

    @staticmethod
    def _now() -> str:
        """Execute the now operation."""
        return datetime.now(timezone.utc).isoformat()
