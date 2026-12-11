"""Role & SoD assignment: pre-screening, time-bound grants, dual-approval exceptions."""

from __future__ import annotations

import logging
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Set
from uuid import uuid4

from src.domain.core.contracts import AuditLogger, Result
from src.domain.rbac.contracts import (
    RBACExecutionGateway,
    RoleBindingDTO,
    RoleBindingRepository,
)
from src.domain.sod.contracts import SoDConstraintDTO, SoDConstraintRepository
from src.domain.user.governance_contracts import (
    APPROVER_ROLE_COMPLIANCE,
    APPROVER_ROLE_DEPARTMENT_HEAD,
    EXCEPTION_STATUS_APPROVED,
    EXCEPTION_STATUS_EXECUTED,
    EXCEPTION_STATUS_PARTIAL,
    EXCEPTION_STATUS_PENDING,
    EXCEPTION_STATUS_REJECTED,
    SOD_SEVERITY_ORDER,
    RoleAssignmentRequestDTO,
    SoDConflictDTO,
    SoDExceptionRequestDTO,
    SoDExceptionRequestRepository,
    SoDScreeningResultDTO,
    TimeBoundAssignmentDTO,
)
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)

ALLOWED_EXPIRATION_DAYS = (30, 60, 90)


def expand_roles(roles: List[str], hierarchy: Dict[str, List[str]]) -> Set[str]:
    """Every role reachable from ``roles`` through inheritance, cycle-safe.

    Shared by role-assignment screening and the SoD violation scan so both use
    one definition of "effective roles".
    """
    seen: Set[str] = set()
    stack = list(roles)
    while stack:
        role = stack.pop()
        if role in seen:
            continue
        seen.add(role)
        stack.extend(hierarchy.get(role, []))
    return seen


class RoleAssignmentService:
    """Screens, executes and time-bounds role assignments for a user."""

    def __init__(
        self,
        binding_repository: RoleBindingRepository,
        constraint_repository: SoDConstraintRepository,
        exception_repository: SoDExceptionRequestRepository,
        executor: RBACExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.binding_repo = binding_repository
        self.constraint_repo = constraint_repository
        self.exception_repo = exception_repository
        self.executor = executor
        self.audit_logger = audit_logger

    # ------------------------------------------------------------------
    # SCREENING
    # ------------------------------------------------------------------

    def screen_assignment(
        self, user_name: str, proposed_role: str
    ) -> Result[SoDScreeningResultDTO]:
        """Evaluate a proposed grant against the SoD matrix before executing it."""
        try:
            hierarchy = self._role_hierarchy()
            direct_roles = self._direct_roles(user_name)
            effective = self._expand(direct_roles, hierarchy)
            proposed_effective = self._expand([proposed_role], hierarchy)

            circular = self._find_cycle(proposed_role, hierarchy)
            constraints = [c for c in self.constraint_repo.find_all() if c.is_enabled]

            conflicts: List[SoDConflictDTO] = []
            for constraint in constraints:
                conflict = self._evaluate(
                    constraint, effective, proposed_effective, direct_roles, hierarchy
                )
                if conflict is not None:
                    conflicts.append(conflict)

            severity = self._highest_severity(conflicts)
            inherited = sorted(effective - set(direct_roles))

            return Result.ok(
                SoDScreeningResultDTO(
                    user_name=user_name,
                    proposed_role=proposed_role,
                    is_compliant=not conflicts and circular is None,
                    severity=severity,
                    conflicts=conflicts,
                    direct_roles=sorted(direct_roles),
                    inherited_roles=inherited,
                    circular_dependency=circular,
                    alternative_roles=self._alternatives(
                        proposed_role, constraints, hierarchy
                    ),
                )
            )
        except AppError as e:
            logger.error("SoD screening failed: %s", e)
            return Result.fail([f"Error screening role assignment: {e}"])

    # ------------------------------------------------------------------
    # ASSIGNMENT
    # ------------------------------------------------------------------

    def assign_role(self, request: RoleAssignmentRequestDTO) -> Result[Dict[str, Any]]:
        """Grant a role once screening passes, or once an exception is approved."""
        try:
            if request.expiration_days is not None and (
                request.expiration_days not in ALLOWED_EXPIRATION_DAYS
            ):
                return Result.fail(
                    [
                        "Temporary access must expire in "
                        f"{', '.join(str(d) for d in ALLOWED_EXPIRATION_DAYS)} days"
                    ]
                )

            screening = self.screen_assignment(request.user_name, request.role_name)
            if not screening.success or screening.value is None:
                return Result.fail(screening.errors or ["Screening failed"])
            result = screening.value

            if result.circular_dependency:
                return Result.fail(
                    [
                        "Circular role dependency detected: "
                        + " -> ".join(result.circular_dependency)
                    ]
                )

            if result.conflicts:
                approved = self._approved_exception(
                    request.user_name, request.role_name, request.override_exception_id
                )
                if approved is None:
                    return Result.fail(
                        [
                            f"SoD conflict blocks this grant ({result.severity}): "
                            + "; ".join(
                                f"{c.rule_id} - already holds {c.conflicting_role}"
                                for c in result.conflicts
                            )
                        ]
                    )

            expiration = self._resolve_expiration(request)
            granted = self.executor.grant_role_to_user(request.role_name, request.user_name)
            if not granted:
                return Result.fail(
                    [f"Failed to grant '{request.role_name}' to '{request.user_name}'"]
                )

            binding = RoleBindingDTO(
                role_name=request.role_name,
                grantee_type="USER",
                grantee_name=request.user_name,
                binding_reason=request.justification or "Assigned via User Management",
                is_exception=bool(request.override_exception_id),
                approved_by=request.override_exception_id,
                expiration_date=expiration,
            )
            self.binding_repo.save(binding)

            if request.override_exception_id:
                self._mark_exception_executed(request.override_exception_id)

            self.audit_logger.log_success(
                action="assign_role",
                target=request.user_name,
                details={
                    "role": request.role_name,
                    "expiration_date": expiration,
                    "exception_id": request.override_exception_id,
                },
            )
            return Result.ok(
                {
                    "user_name": request.user_name,
                    "role_name": request.role_name,
                    "binding_id": f"{binding.role_name}:{binding.grantee_name}",
                    "expiration_date": expiration,
                }
            )
        except AppError as e:
            self.audit_logger.log_failure(
                action="assign_role", target=request.user_name, errors=[str(e)]
            )
            return Result.fail([f"Error assigning role: {e}"])

    def get_time_bound_assignments(
        self, user_name: Optional[str] = None
    ) -> Result[List[TimeBoundAssignmentDTO]]:
        """Active assignments that carry an expiry date."""
        try:
            bindings = (
                self.binding_repo.find_by_grantee(user_name)
                if user_name
                else self.binding_repo.find_all()
            )
            now = datetime.now(timezone.utc)
            assignments: List[TimeBoundAssignmentDTO] = []
            for binding in bindings:
                if not binding.expiration_date:
                    continue
                expires = self._parse(binding.expiration_date)
                if expires is None:
                    continue
                assignments.append(
                    TimeBoundAssignmentDTO(
                        user_name=binding.grantee_name,
                        role_name=binding.role_name,
                        expiration_date=binding.expiration_date,
                        days_remaining=(expires - now).days,
                        binding_id=f"{binding.role_name}:{binding.grantee_name}",
                    )
                )
            assignments.sort(key=lambda a: a.days_remaining)
            return Result.ok(assignments)
        except AppError as e:
            return Result.fail([f"Error retrieving time-bound assignments: {e}"])

    def revoke_expired_assignments(self) -> Result[Dict[str, Any]]:
        """Revoke every assignment whose expiry has passed."""
        try:
            expired = [
                a
                for a in (self.get_time_bound_assignments().value or [])
                if a.days_remaining < 0
            ]
            revoked: List[str] = []
            failed: List[str] = []
            for assignment in expired:
                if self.executor.revoke_role_from_user(
                    assignment.role_name, assignment.user_name
                ):
                    self.binding_repo.delete_binding(
                        assignment.role_name, assignment.user_name
                    )
                    revoked.append(f"{assignment.role_name} -> {assignment.user_name}")
                else:
                    failed.append(f"{assignment.role_name} -> {assignment.user_name}")

            self.audit_logger.log_success(
                action="revoke_expired_assignments",
                target="ALL",
                details={"revoked": len(revoked), "failed": len(failed)},
            )
            return Result.ok({"revoked": revoked, "failed": failed})
        except AppError as e:
            return Result.fail([f"Error revoking expired assignments: {e}"])

    # ------------------------------------------------------------------
    # EXCEPTION WORKBENCH
    # ------------------------------------------------------------------

    def request_exception(
        self,
        user_name: str,
        role_name: str,
        justification: str,
        requested_by: Optional[str] = None,
        expiration_days: Optional[int] = None,
    ) -> Result[SoDExceptionRequestDTO]:
        """Open a dual-approval exception for a conflicting grant."""
        try:
            if not justification:
                return Result.fail(["A written justification is mandatory"])

            screening = self.screen_assignment(user_name, role_name)
            if not screening.success or screening.value is None:
                return Result.fail(screening.errors or ["Screening failed"])
            if not screening.value.conflicts:
                return Result.fail(
                    ["No SoD conflict found - the role can be granted without an exception"]
                )

            conflict = screening.value.conflicts[0]
            expires = (
                (
                    datetime.now(timezone.utc) + timedelta(days=expiration_days)
                ).isoformat()
                if expiration_days
                else None
            )
            request = SoDExceptionRequestDTO(
                exception_id=str(uuid4()),
                user_name=user_name,
                role_name=role_name,
                conflict_rule_id=conflict.rule_id,
                severity=conflict.severity,
                justification=justification,
                status=EXCEPTION_STATUS_PENDING,
                expiration_date=expires,
                created_at=self._now(),
                requested_by=requested_by,
            )
            saved = self.exception_repo.save(request)
            self.audit_logger.log_success(
                action="request_sod_exception",
                target=user_name,
                details={"role": role_name, "rule": conflict.rule_id},
            )
            return Result.ok(saved)
        except AppError as e:
            return Result.fail([f"Error requesting SoD exception: {e}"])

    def approve_exception(
        self, exception_id: str, approver: str, approver_role: str
    ) -> Result[SoDExceptionRequestDTO]:
        """Record a department-head or compliance sign-off."""
        try:
            request = self.exception_repo.find_by_id(exception_id)
            if request is None:
                return Result.fail([f"Exception '{exception_id}' not found"])
            if request.status == EXCEPTION_STATUS_REJECTED:
                return Result.fail(["This exception has already been rejected"])

            role = (approver_role or "").upper()
            if role == APPROVER_ROLE_DEPARTMENT_HEAD:
                if request.department_head_approver:
                    return Result.fail(["Department head approval already recorded"])
                updated = replace(
                    request,
                    department_head_approver=approver,
                    department_head_approved_at=self._now(),
                )
            elif role == APPROVER_ROLE_COMPLIANCE:
                if request.compliance_approver:
                    return Result.fail(["Compliance approval already recorded"])
                updated = replace(
                    request,
                    compliance_approver=approver,
                    compliance_approved_at=self._now(),
                )
            else:
                return Result.fail(
                    [
                        "Approver role must be "
                        f"{APPROVER_ROLE_DEPARTMENT_HEAD} or {APPROVER_ROLE_COMPLIANCE}"
                    ]
                )

            if updated.department_head_approver and updated.compliance_approver:
                if updated.department_head_approver == updated.compliance_approver:
                    return Result.fail(
                        ["Dual approval requires two different approvers"]
                    )
                updated = replace(updated, status=EXCEPTION_STATUS_APPROVED)
            else:
                updated = replace(updated, status=EXCEPTION_STATUS_PARTIAL)

            saved = self.exception_repo.save(updated)
            self.audit_logger.log_success(
                action="approve_sod_exception",
                target=saved.user_name,
                details={"approver": approver, "role": role, "status": saved.status},
            )
            return Result.ok(saved)
        except AppError as e:
            return Result.fail([f"Error approving SoD exception: {e}"])

    def reject_exception(
        self, exception_id: str, approver: str, reason: str
    ) -> Result[SoDExceptionRequestDTO]:
        """Reject an exception request outright."""
        try:
            request = self.exception_repo.find_by_id(exception_id)
            if request is None:
                return Result.fail([f"Exception '{exception_id}' not found"])
            saved = self.exception_repo.save(
                replace(
                    request,
                    status=EXCEPTION_STATUS_REJECTED,
                    rejected_by=approver,
                    rejection_reason=reason,
                )
            )
            self.audit_logger.log_success(
                action="reject_sod_exception",
                target=saved.user_name,
                details={"approver": approver, "reason": reason},
            )
            return Result.ok(saved)
        except AppError as e:
            return Result.fail([f"Error rejecting SoD exception: {e}"])

    def get_exceptions(
        self, user_name: Optional[str] = None
    ) -> Result[List[SoDExceptionRequestDTO]]:
        """Exception requests, newest first."""
        try:
            requests = (
                self.exception_repo.find_by_user(user_name)
                if user_name
                else self.exception_repo.find_all()
            )
            requests.sort(key=lambda r: r.created_at or "", reverse=True)
            return Result.ok(requests)
        except AppError as e:
            return Result.fail([f"Error retrieving SoD exceptions: {e}"])

    # ------------------------------------------------------------------
    # INTERNALS
    # ------------------------------------------------------------------

    def _direct_roles(self, user_name: str) -> List[str]:
        """Roles granted directly to the user, from the governance bindings."""
        return [b.role_name for b in self.binding_repo.find_by_grantee(user_name)]

    def _role_hierarchy(self) -> Dict[str, List[str]]:
        """parent role -> roles it inherits, as reported by the engine."""
        try:
            return self.executor.get_actual_role_hierarchy() or {}
        except AppError as e:
            logger.warning("Could not read role hierarchy: %s", e)
            return {}

    def _expand(self, roles: List[str], hierarchy: Dict[str, List[str]]) -> Set[str]:
        """Every role reachable from the given roles, including themselves."""
        return expand_roles(roles, hierarchy)

    def _path_to(
        self, start: str, target: str, hierarchy: Dict[str, List[str]]
    ) -> List[str]:
        """A grant path from start to target, empty when unreachable."""
        stack: List[List[str]] = [[start]]
        visited: Set[str] = set()
        while stack:
            path = stack.pop()
            node = path[-1]
            if node == target:
                return path
            if node in visited:
                continue
            visited.add(node)
            for child in hierarchy.get(node, []):
                stack.append(path + [child])
        return []

    def _find_cycle(
        self, role: str, hierarchy: Dict[str, List[str]]
    ) -> Optional[List[str]]:
        """The cycle containing role, if the hierarchy loops back on itself."""
        for child in hierarchy.get(role, []):
            path = self._path_to(child, role, hierarchy)
            if path:
                return [role] + path
        return None

    def _evaluate(
        self,
        constraint: SoDConstraintDTO,
        effective: Set[str],
        proposed_effective: Set[str],
        direct_roles: List[str],
        hierarchy: Dict[str, List[str]],
    ) -> Optional[SoDConflictDTO]:
        """Execute the evaluate operation."""
        role_a = constraint.role_or_function_a
        role_b = constraint.role_or_function_b

        for held_side, proposed_side in ((role_a, role_b), (role_b, role_a)):
            if held_side in effective and proposed_side in proposed_effective:
                is_inherited = held_side not in direct_roles
                path: List[str] = []
                if is_inherited:
                    for direct in direct_roles:
                        path = self._path_to(direct, held_side, hierarchy)
                        if path:
                            break
                return SoDConflictDTO(
                    rule_id=constraint.constraint_name,
                    rule_name=constraint.constraint_type,
                    severity=constraint.severity,
                    conflicting_role=held_side,
                    is_inherited=is_inherited,
                    inheritance_path=path,
                    risk_impact=constraint.description,
                )
        return None

    def _alternatives(
        self,
        proposed_role: str,
        constraints: List[SoDConstraintDTO],
        hierarchy: Dict[str, List[str]],
    ) -> List[str]:
        """Roles that read like the proposed one but appear in no SoD rule."""
        conflicting: Set[str] = set()
        for constraint in constraints:
            conflicting.add(constraint.role_or_function_a)
            conflicting.add(constraint.role_or_function_b)

        prefix = proposed_role.rsplit("_", 1)[0] if "_" in proposed_role else proposed_role
        return sorted(
            role
            for role in hierarchy
            if role != proposed_role
            and role not in conflicting
            and role.startswith(prefix)
        )[:5]

    def _highest_severity(self, conflicts: List[SoDConflictDTO]) -> Optional[str]:
        """The most severe severity across the conflicts."""
        if not conflicts:
            return None
        return max(
            (c.severity for c in conflicts),
            key=lambda s: SOD_SEVERITY_ORDER.index(s.upper())
            if s and s.upper() in SOD_SEVERITY_ORDER
            else 0,
        )

    def _approved_exception(
        self, user_name: str, role_name: str, exception_id: Optional[str]
    ) -> Optional[SoDExceptionRequestDTO]:
        """A fully approved, unexecuted exception covering this grant."""
        candidates = (
            [self.exception_repo.find_by_id(exception_id)]
            if exception_id
            else self.exception_repo.find_by_user(user_name)
        )
        for candidate in candidates:
            if (
                candidate is not None
                and candidate.user_name == user_name
                and candidate.role_name == role_name
                and candidate.status == EXCEPTION_STATUS_APPROVED
                and candidate.is_fully_approved
            ):
                return candidate
        return None

    def _mark_exception_executed(self, exception_id: str) -> None:
        """Close out an exception once the grant it authorised has run."""
        request = self.exception_repo.find_by_id(exception_id)
        if request is not None:
            self.exception_repo.save(
                replace(
                    request, status=EXCEPTION_STATUS_EXECUTED, executed_at=self._now()
                )
            )

    def _resolve_expiration(self, request: RoleAssignmentRequestDTO) -> Optional[str]:
        """The effective expiry for a request, from days or an explicit date."""
        if request.expiration_date:
            return request.expiration_date
        if request.expiration_days:
            return (
                datetime.now(timezone.utc) + timedelta(days=request.expiration_days)
            ).isoformat()
        return None

    @staticmethod
    def _parse(value: str) -> Optional[datetime]:
        """Parse a stored ISO timestamp, tolerating naive values."""
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)

    @staticmethod
    def _now() -> str:
        """Execute the now operation."""
        return datetime.now(timezone.utc).isoformat()
