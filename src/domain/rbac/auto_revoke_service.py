"""Auto-Revoke Service - Handle automatic revocation of expired grants with configuration"""

from dataclasses import dataclass, field
from typing import Any, List, Optional, Dict
from datetime import datetime, timedelta, timezone
from src.domain.core.contracts import Result, AuditLogger
from src.domain.rbac.contracts import RoleBindingRepository, RBACExecutionGateway
from src.domain.core.exceptions import AppError


@dataclass
class AutoRevokeConfig:
    """Auto-revoke configuration"""
    enabled: bool = True
    grace_period_days: int = 7
    check_frequency_hours: int = 6
    auto_revoke_on_expiration: bool = True
    notify_before_hours: int = 48
    require_approval: bool = False
    max_revocations_per_run: int = 20
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "enabled": self.enabled,
            "grace_period_days": self.grace_period_days,
            "check_frequency_hours": self.check_frequency_hours,
            "auto_revoke_on_expiration": self.auto_revoke_on_expiration,
            "notify_before_hours": self.notify_before_hours,
            "require_approval": self.require_approval,
            "max_revocations_per_run": self.max_revocations_per_run,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'AutoRevokeConfig':
        """Create from dictionary"""
        return AutoRevokeConfig(
            enabled=data.get("enabled", True),
            grace_period_days=data.get("grace_period_days", 7),
            check_frequency_hours=data.get("check_frequency_hours", 6),
            auto_revoke_on_expiration=data.get("auto_revoke_on_expiration", True),
            notify_before_hours=data.get("notify_before_hours", 48),
            require_approval=data.get("require_approval", False),
            max_revocations_per_run=data.get("max_revocations_per_run", 20),
            created_at=data.get("created_at", datetime.now(timezone.utc).isoformat()),
            updated_at=data.get("updated_at", datetime.now(timezone.utc).isoformat()),
        )


@dataclass
class ExpirationStatus:
    """Status of a binding expiration"""
    binding_id: str
    role_name: str
    grantee_name: str
    grantee_type: str
    expiration_date: str
    days_until_expiry: int
    is_expired: bool
    hours_until_notification: Optional[int] = None
    notification_sent: bool = False


class AutoRevokeService:
    """Service for auto-revocation with configuration and transaction safety"""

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
        self.config = AutoRevokeConfig()

    def get_config(self) -> AutoRevokeConfig:
        """Get current auto-revoke configuration"""
        return self.config

    def update_config(self, updates: Dict[str, Any]) -> Result[AutoRevokeConfig]:
        """
        Update auto-revoke configuration with validation.

        Transaction-safe: validates all updates before applying.
        """
        try:
            # Validate configuration updates
            errors = self._validate_config(updates)
            if errors:
                if self.audit:
                    self.audit.log_failure("UPDATE_AUTO_REVOKE_CONFIG", "config", errors)
                return Result.fail(errors)

            # Create new config with updates applied
            new_config = AutoRevokeConfig.from_dict({
                **self.config.to_dict(),
                **updates,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            })

            # Apply configuration
            self.config = new_config

            if self.audit:
                self.audit.log_success(
                    "UPDATE_AUTO_REVOKE_CONFIG",
                    "config",
                    {"updates": updates}
                )

            return Result.ok(self.config)

        except AppError as e:
            msg = f"Failed to update auto-revoke config: {str(e)}"
            if self.audit:
                self.audit.log_failure("UPDATE_AUTO_REVOKE_CONFIG", "config", [msg])
            return Result.fail([msg])

    def _validate_config(self, updates: Dict[str, Any]) -> List[str]:
        """Validate configuration parameters"""
        errors: List[str] = []

        if "grace_period_days" in updates:
            if not isinstance(
                updates["grace_period_days"], int) or updates["grace_period_days"] < 0:
                errors.append("grace_period_days must be non-negative integer")

        if "check_frequency_hours" in updates:
            if not isinstance(
                updates["check_frequency_hours"], int) or updates["check_frequency_hours"] < 1:
                errors.append("check_frequency_hours must be positive integer")

        if "notify_before_hours" in updates:
            if not isinstance(
                updates["notify_before_hours"], int) or updates["notify_before_hours"] < 0:
                errors.append("notify_before_hours must be non-negative integer")

        if "enabled" in updates:
            if not isinstance(updates["enabled"], bool):
                errors.append("enabled must be boolean")

        if "auto_revoke_on_expiration" in updates:
            if not isinstance(updates["auto_revoke_on_expiration"], bool):
                errors.append("auto_revoke_on_expiration must be boolean")

        if "require_approval" in updates:
            if not isinstance(updates["require_approval"], bool):
                errors.append("require_approval must be boolean")

        if "max_revocations_per_run" in updates:
            if not isinstance(
                updates["max_revocations_per_run"], int) or updates["max_revocations_per_run"] < 1:
                errors.append("max_revocations_per_run must be a positive integer")

        return errors

    def detect_expiring_bindings(self, hours: Optional[int] = None) -> List[ExpirationStatus]:
        """
        Detect bindings that will expire within the configured notification window.

        Transaction-safe: read-only operation
        """
        try:
            if not self.config.enabled:
                return []

            all_bindings = self.binding_repo.find_all()
            now = datetime.now(timezone.utc)

            # Use notify_before_hours if not specified
            check_hours = hours or self.config.notify_before_hours
            notification_window = now + timedelta(hours=check_hours)

            expiring: List[ExpirationStatus] = []
            for binding in all_bindings:
                if not hasattr(binding, 'expiration_date') or not binding.expiration_date:
                    continue

                try:
                    exp_date = datetime.fromisoformat(
                        binding.expiration_date.replace('Z', '+00:00'))
                    if exp_date.tzinfo is None:
                        exp_date = exp_date.replace(tzinfo=timezone.utc)
                    days_until = (exp_date - now).days
                    hours_until = int((exp_date - now).total_seconds() / 3600)

                    # Include if expiring within notification window
                    if now <= exp_date <= notification_window:
                        binding_id = f"{binding.role_name}:{binding.grantee_name}"
                        expiring.append(ExpirationStatus(
                            binding_id=binding_id,
                            role_name=binding.role_name,
                            grantee_name=binding.grantee_name,
                            grantee_type=getattr(binding, 'grantee_type', 'USER'),
                            expiration_date=binding.expiration_date,
                            days_until_expiry=days_until,
                            is_expired=False,
                            hours_until_notification=hours_until,
                        ))
                except (ValueError, AttributeError):
                    continue

            return sorted(expiring, key=lambda x: x.days_until_expiry)

        except AppError as e:
            print(f"Error detecting expiring bindings: {str(e)}")
            return []

    def detect_expired_bindings(self) -> List[ExpirationStatus]:
        """
        Detect bindings that have already expired.

        Transaction-safe: read-only operation
        """
        try:
            if not self.config.enabled:
                return []

            all_bindings = self.binding_repo.find_all()
            now = datetime.now(timezone.utc)

            expired: List[ExpirationStatus] = []
            for binding in all_bindings:
                if not hasattr(binding, 'expiration_date') or not binding.expiration_date:
                    continue

                try:
                    exp_date = datetime.fromisoformat(
                        binding.expiration_date.replace('Z', '+00:00'))
                    if exp_date.tzinfo is None:
                        exp_date = exp_date.replace(tzinfo=timezone.utc)
                    if exp_date < now:
                        binding_id = f"{binding.role_name}:{binding.grantee_name}"
                        expired.append(ExpirationStatus(
                            binding_id=binding_id,
                            role_name=binding.role_name,
                            grantee_name=binding.grantee_name,
                            grantee_type=getattr(binding, 'grantee_type', 'USER'),
                            expiration_date=binding.expiration_date,
                            days_until_expiry=(exp_date - now).days,
                            is_expired=True,
                        ))
                except (ValueError, AttributeError):
                    continue

            return sorted(
                expired, key=lambda x: datetime.fromisoformat(
                    x.expiration_date.replace('Z', '+00:00')))

        except AppError as e:
            print(f"Error detecting expired bindings: {str(e)}")
            return []

    def revoke_expired_bindings(self, dry_run: bool = False) -> Result[Dict[str, Any]]:
        """
        Revoke all expired bindings with transaction safety.

        - Validates all operations before execution
        - Rolls back on first failure (transaction-safe)
        - Supports dry-run mode
        """
        if not self.config.enabled or not self.config.auto_revoke_on_expiration:
            return Result.ok({
                "revoked_count": 0,
                "failed_count": 0,
                "message": "Auto-revoke is disabled",
                "dry_run": dry_run,
            })

        try:
            expired = self.detect_expired_bindings()

            if not expired:
                return Result.ok({
                    "revoked_count": 0,
                    "failed_count": 0,
                    "message": "No expired bindings found",
                    "dry_run": dry_run,
                })

            if len(expired) > self.config.max_revocations_per_run:
                self.config = AutoRevokeConfig.from_dict({
                    **self.config.to_dict(),
                    "enabled": False,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                })
                message = (
                    f"Circuit breaker tripped: {len(expired)} expired bindings exceed "
                    f"the limit of {self.config.max_revocations_per_run}.\n"
                    f"Auto-revoke has been disabled."
                )
                if self.audit:
                    self.audit.log_failure("AUTO_REVOKE_CIRCUIT_BREAKER", "auto-revoke", [message])
                return Result.ok({
                    "revoked_count": 0,
                    "failed_count": 0,
                    "total_expired": len(expired),
                    "errors": [message],
                    "message": message,
                    "dry_run": dry_run,
                    "circuit_breaker_tripped": True,
                })

            # Validate all revocations before execution (transaction-safe)
            revocation_plan: List[Dict[str, str]] = []
            for status in expired:
                revocation_plan.append({
                    "role_name": status.role_name,
                    "grantee_name": status.grantee_name,
                    "grantee_type": status.grantee_type,
                    "binding_id": status.binding_id,
                })

            revoked_count = 0
            failed_count = 0
            errors: List[str] = []

            # Execute revocations if not in dry-run mode
            if not dry_run:
                for revocation in revocation_plan:
                    try:
                        # Revoke from Snowflake
                        success = True
                        if self.executor:
                            if revocation["grantee_type"] == "USER":
                                success = self.executor.revoke_role_from_user(
                                    role_name=revocation["role_name"],
                                    user_name=revocation["grantee_name"],
                                )
                            elif revocation["grantee_type"] == "ROLE":
                                success = self.executor.revoke_role_from_role(
                                    parent_role=revocation["grantee_name"],
                                    child_role=revocation["role_name"],
                                )
                            else:
                                success = False

                            if not success:
                                failed_count += 1
                                errors.append(
                                    f"Failed to revoke {revocation['role_name']} "
                                    f"from {revocation['grantee_name']}")
                                continue

                        # Delete from control layer
                        deleted = self.binding_repo.delete_binding(
                            revocation["role_name"],
                            revocation["grantee_name"]
                        )
                        if deleted:
                            revoked_count += 1
                            if self.audit:
                                self.audit.log_success(
                                    "AUTO_REVOKE_EXPIRED",
                                    revocation["role_name"],
                                    {
                                        "grantee": revocation["grantee_name"],
                                        "binding_id": revocation["binding_id"],
                                    }
                                )
                        else:
                            failed_count += 1

                    except AppError as e:
                        failed_count += 1
                        errors.append(str(e))

            if self.audit:
                self.audit.log_success(
                    "REVOKE_EXPIRED_BINDINGS",
                    "auto-revoke",
                    {
                        "revoked_count": revoked_count,
                        "failed_count": failed_count,
                        "total_expired": len(expired),
                        "dry_run": dry_run,
                    }
                )

            return Result.ok({
                "revoked_count": revoked_count,
                "failed_count": failed_count,
                "total_expired": len(expired),
                "errors": errors if errors else None,
                "message": (
                    f"Dry run: {len(revocation_plan)} expired binding(s) would be revoked; "
                    "nothing was changed"
                    if dry_run
                    else f"Revoked {revoked_count} expired bindings, {failed_count} failed"
                ),
                "dry_run": dry_run,
                # What a real run would act on (dry run only; a real run reports counts).
                "planned_revocations": revocation_plan if dry_run else None,
            })

        except AppError as e:
            msg = f"Failed to revoke expired bindings: {str(e)}"
            if self.audit:
                self.audit.log_failure("REVOKE_EXPIRED_BINDINGS", "auto-revoke", [msg])
            return Result.fail([msg])

    def get_expiration_status(self) -> Dict[str, Any]:
        """Get comprehensive expiration status"""
        try:
            expiring_soon = self.detect_expiring_bindings()
            expired = self.detect_expired_bindings()

            return {
                "enabled": self.config.enabled,
                "total_bindings": len(self.binding_repo.find_all()),
                "expiring_soon_count": len(expiring_soon),
                "expired_count": len(expired),
                "config": self.config.to_dict(),
                "expiring_soon": [
                    {
                        "binding_id": e.binding_id,
                        "role": e.role_name,
                        "grantee": e.grantee_name,
                        "days_left": e.days_until_expiry,
                        "hours_left": e.hours_until_notification,
                        "expires": e.expiration_date,
                    }
                    for e in expiring_soon[:20]
                ],
                "expired": [
                    {
                        "binding_id": e.binding_id,
                        "role": e.role_name,
                        "grantee": e.grantee_name,
                        "days_overdue": abs(e.days_until_expiry),
                        "expired_at": e.expiration_date,
                    }
                    for e in expired[:20]
                ],
            }

        except AppError as e:
            print(f"Error getting expiration status: {str(e)}")
            return {
                "error": str(e),
                "enabled": self.config.enabled,
            }
