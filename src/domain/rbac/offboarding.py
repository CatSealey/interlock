"""Offboarding Service - Handle graceful user offboarding with grace periods"""

import logging

from typing import Any, Dict, Optional
from datetime import datetime, timedelta, timezone
from src.domain.core.contracts import Result, AuditLogger
from src.domain.rbac.contracts import RoleBindingRepository, RBACExecutionGateway, RoleBindingDTO
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class OffboardingService:
    """Service for graceful user offboarding with optional grace periods"""

    def __init__(
        self,
        binding_repository: RoleBindingRepository,
        executor: Optional[RBACExecutionGateway] = None,
        audit_logger: Optional[AuditLogger] = None,
    ):
        """Initialize the component."""
        self.binding_repo = binding_repository
        self.executor = executor
        self.audit = audit_logger

    def offboard_user(
        self,
        user_name: str,
        grace_period_days: int = 0,
        reason: str = "",
    ) -> Result[Dict[str, Any]]:
        """
        Offboard a user by revoking all role bindings.

        Args:
            user_name: User to offboard
            grace_period_days: Days to wait before actual revocation (0 = immediate)
            reason: Reason for offboarding

        Returns:
            Result with offboarding details (revoked_count, scheduled_count)
        """
        try:
            # Get all active bindings for this user
            all_bindings = self.binding_repo.find_all()
            user_bindings = [
                b for b in all_bindings
                if b.grantee_name == user_name and b.grantee_type == "USER"
            ]

            if not user_bindings:
                msg = f"No active role bindings found for user: {user_name}"
                if self.audit:
                    self.audit.log_failure("OFFBOARD_USER", user_name, [msg])
                return Result.fail([msg])

            revoked_count = 0
            scheduled_count = 0
            revocation_date: Optional[datetime] = None

            if grace_period_days <= 0:
                # Immediate revocation
                for binding in user_bindings:
                    success = self._revoke_binding(binding)
                    if success:
                        revoked_count += 1
            else:
                # Scheduled revocation - mark for future revocation
                revocation_date = datetime.now(timezone.utc) + timedelta(days=grace_period_days)
                for binding in user_bindings:
                    self._schedule_revocation(binding, revocation_date)
                    scheduled_count += 1

            # Audit
            details = {
                "grace_period_days": grace_period_days,
                "reason": reason,
                "revoked_count": revoked_count,
                "scheduled_count": scheduled_count,
            }

            action = "OFFBOARD_IMMEDIATE" if grace_period_days <= 0 else "OFFBOARD_STAGED"
            if self.audit:
                self.audit.log_success(action, user_name, details)

            return Result.ok({
                "user_name": user_name,
                "revoked_count": revoked_count,
                "scheduled_count": scheduled_count,
                "revocation_date": revocation_date.isoformat() if revocation_date else None,
                "grace_period_days": grace_period_days,
            })

        except AppError as e:
            msg = f"Failed to offboard user: {str(e)}"
            if self.audit:
                self.audit.log_failure("OFFBOARD_USER", user_name, [msg])
            return Result.fail([msg])

    @staticmethod
    def _is_revocation_due(binding: RoleBindingDTO, now: datetime) -> bool:
        """Whether this binding's scheduled revocation has come due.

        An unparseable ``revocation_scheduled_for`` skips that binding rather
        than aborting the sweep: one corrupt stored timestamp must not stop
        every other scheduled revocation from being processed.
        """
        scheduled = getattr(binding, 'revocation_scheduled_for', None)
        if not scheduled:
            return False
        try:
            return datetime.fromisoformat(scheduled) <= now
        except (ValueError, TypeError):
            logger.warning(
                'Skipping binding %s:%s - unparseable revocation_scheduled_for %r',
                getattr(binding, 'role_name', '?'),
                getattr(binding, 'grantee_name', '?'),
                scheduled,
            )
            return False

    def process_scheduled_revocations(self) -> Result[Dict[str, Any]]:
        """
        Process Any scheduled revocations that have expired.

        Returns:
            Result with count of revoked bindings
        """
        try:
            # Get all bindings that are scheduled for revocation
            all_bindings = self.binding_repo.find_all()
            now = datetime.now(timezone.utc)

            expired_bindings = [
                b for b in all_bindings if self._is_revocation_due(b, now)
            ]

            revoked_count = 0
            for binding in expired_bindings:
                success = self._revoke_binding(binding)
                if success:
                    revoked_count += 1

            if self.audit:
                self.audit.log_success(
                    "PROCESS_SCHEDULED_REVOCATIONS",
                    "scheduler",
                    {"revoked_count": revoked_count}
                )

            return Result.ok({
                "revoked_count": revoked_count,
                "processed_at": now.isoformat(),
            })

        except AppError as e:
            msg = f"Failed to process scheduled revocations: {str(e)}"
            if self.audit:
                self.audit.log_failure("PROCESS_SCHEDULED_REVOCATIONS", "scheduler", [msg])
            return Result.fail([msg])

    def _revoke_binding(self, binding: RoleBindingDTO) -> bool:
        """Revoke a single binding in Snowflake"""
        try:
            if not self.executor:
                return False

            if binding.grantee_type == "USER":
                return self.executor.revoke_role_from_user(
                    role_name=binding.role_name,
                    user_name=binding.grantee_name,
                )
            elif binding.grantee_type == "ROLE":
                return self.executor.revoke_role_from_role(
                    parent_role=binding.grantee_name,
                    child_role=binding.role_name,
                )
            return False

        except AppError as e:
            print(f"❌ Failed to revoke binding: {str(e)}")
            return False

    def _schedule_revocation(self, binding: RoleBindingDTO, revocation_date: datetime) -> None:
        """Schedule a binding for future revocation"""
        # For MVP, we store this in metadata or a separate tracking structure
        # This could be enhanced to use a separate scheduled_revocations table
        # For now, we log the scheduled revocation in the audit log
        if self.audit:
            self.audit.log_success(
                "SCHEDULE_REVOCATION",
                binding.grantee_name,
                {
                    "role_name": binding.role_name,
                    "scheduled_for": revocation_date.isoformat(),
                }
            )
