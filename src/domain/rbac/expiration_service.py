"""Role Expiration Service - Handle role binding expiration and auto-revocation"""

from dataclasses import dataclass
from typing import Any, List, Optional, Dict
from datetime import datetime, timedelta, timezone
from src.domain.core.contracts import Result, AuditLogger
from src.domain.rbac.contracts import RoleBindingRepository, RBACExecutionGateway, RoleBindingDTO
from src.domain.core.exceptions import AppError


@dataclass
class ExpiringBinding:
    """A role binding that is expiring or has expired"""
    role_name: str
    grantee_name: str
    grantee_type: str
    expiration_date: str  # ISO format
    days_until_expiry: int
    is_expired: bool
    binding_reason: Optional[str] = None


class ExpirationService:
    """Service for managing role binding expiration and auto-revocation"""

    # Days before expiry to send warning notification
    WARNING_THRESHOLD = 7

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

    def get_expiring_soon(self, days: int = WARNING_THRESHOLD) -> List[ExpiringBinding]:
        """Get all role bindings expiring within N days"""
        try:
            all_bindings = self.binding_repo.find_all()
            now = datetime.now(timezone.utc)
            warning_date = now + timedelta(days=days)

            expiring = []
            for binding in all_bindings:
                if hasattr(binding, 'expiration_date') and binding.expiration_date:
                    try:
                        exp_date = datetime.fromisoformat(
                            binding.expiration_date.replace('Z', '+00:00'))
                        if now <= exp_date <= warning_date:
                            days_until = (exp_date - now).days
                            expiring.append(ExpiringBinding(
                                role_name=binding.role_name,
                                grantee_name=binding.grantee_name,
                                grantee_type=binding.grantee_type,
                                expiration_date=binding.expiration_date,
                                days_until_expiry=days_until,
                                is_expired=False,
                                binding_reason=getattr(binding, 'binding_reason', None),
                            ))
                    except (ValueError, AttributeError):
                        pass

            return sorted(expiring, key=lambda x: x.days_until_expiry)

        except AppError as e:
            print(f"❌ Error checking expiring bindings: {str(e)}")
            return []

    def get_expired_bindings(self) -> List[ExpiringBinding]:
        """Get all role bindings that have already expired"""
        try:
            all_bindings = self.binding_repo.find_all()
            now = datetime.now(timezone.utc)

            expired = []
            for binding in all_bindings:
                if hasattr(binding, 'expiration_date') and binding.expiration_date:
                    try:
                        exp_date = datetime.fromisoformat(
                            binding.expiration_date.replace('Z', '+00:00'))
                        if exp_date < now:
                            expired.append(ExpiringBinding(
                                role_name=binding.role_name,
                                grantee_name=binding.grantee_name,
                                grantee_type=binding.grantee_type,
                                expiration_date=binding.expiration_date,
                                days_until_expiry=-1,
                                is_expired=True,
                                binding_reason=getattr(binding, 'binding_reason', None),
                            ))
                    except (ValueError, AttributeError):
                        pass

            return sorted(
                expired, key=lambda x: datetime.fromisoformat(
                    x.expiration_date.replace('Z', '+00:00')))

        except AppError as e:
            print(f"❌ Error checking expired bindings: {str(e)}")
            return []

    def process_expired_bindings(self) -> Result[Dict]:
        """Automatically revoke bindings that have expired"""
        try:
            expired = self.get_expired_bindings()

            if not expired:
                return Result.ok({
                    "revoked_count": 0,
                    "failed_count": 0,
                    "message": "No expired bindings found",
                })

            revoked_count = 0
            failed_count = 0
            errors = []

            for binding in expired:
                try:
                    # Revoke from Snowflake
                    if self.executor:
                        if binding.grantee_type == "USER":
                            success = self.executor.revoke_role_from_user(
                                role_name=binding.role_name,
                                user_name=binding.grantee_name,
                            )
                        elif binding.grantee_type == "ROLE":
                            success = self.executor.revoke_role_from_role(
                                parent_role=binding.grantee_name,
                                child_role=binding.role_name,
                            )
                        else:
                            success = False

                        if not success:
                            failed_count += 1
                            errors.append(
                                f"Failed to revoke {binding.role_name} from {binding.grantee_name}")
                            continue

                    # Delete from control layer
                    deleted = self.binding_repo.delete_binding(
                        binding.role_name, binding.grantee_name)
                    if deleted:
                        revoked_count += 1
                        if self.audit:
                            self.audit.log_success(
                                "AUTO_REVOKE_EXPIRED",
                                binding.role_name,
                                {
                                    "user": binding.grantee_name,
                                    "expired_at": binding.expiration_date,
                                }
                            )
                    else:
                        failed_count += 1

                except AppError as e:
                    failed_count += 1
                    errors.append(str(e))

            if self.audit:
                self.audit.log_success(
                    "PROCESS_EXPIRED_BINDINGS",
                    "scheduler",
                    {
                        "revoked_count": revoked_count,
                        "failed_count": failed_count,
                    }
                )

            return Result.ok({
                "revoked_count": revoked_count,
                "failed_count": failed_count,
                "errors": errors,
                "message": f"Revoked {revoked_count} expired bindings, {failed_count} failed",
            })

        except AppError as e:
            msg = f"Failed to process expired bindings: {str(e)}"
            if self.audit:
                self.audit.log_failure("PROCESS_EXPIRED_BINDINGS", "scheduler", [msg])
            return Result.fail([msg])

    def extend_binding(
            self, role_name: str, grantee_name: str, new_expiration_date: str) -> Result[bool]:
        """Extend a binding's expiration date"""
        try:
            # Get current binding
            all_bindings = self.binding_repo.find_all()
            binding = None
            for b in all_bindings:
                if b.role_name == role_name and b.grantee_name == grantee_name:
                    binding = b
                    break

            if not binding:
                return Result.fail([f"Binding not found: {role_name} → {grantee_name}"])

            # Persist the updated binding while retaining its existing metadata.
            self.binding_repo.save(RoleBindingDTO(
                role_name=binding.role_name,
                grantee_type=binding.grantee_type,
                grantee_name=binding.grantee_name,
                binding_reason=getattr(binding, 'binding_reason', None),
                is_exception=getattr(binding, 'is_exception', False),
                approved_by=getattr(binding, 'approved_by', None),
                expiration_date=new_expiration_date,
                revocation_scheduled_for=getattr(
                    binding, 'revocation_scheduled_for', None),
            ))

            if self.audit:
                self.audit.log_success(
                    "EXTEND_BINDING",
                    role_name,
                    {
                        "user": grantee_name,
                        "old_expiration": getattr(binding, 'expiration_date', 'None'),
                        "new_expiration": new_expiration_date,
                    }
                )

            return Result.ok(True)

        except AppError as e:
            msg = f"Failed to extend binding: {str(e)}"
            if self.audit:
                self.audit.log_failure("EXTEND_BINDING", role_name, [msg])
            return Result.fail([msg])

    def get_expiration_status(self) -> Dict[str, Any]:
        """Get overall expiration status"""
        try:
            expiring_soon = self.get_expiring_soon()
            expired = self.get_expired_bindings()

            return {
                "total_bindings": len(
                    self.binding_repo.find_all()) if hasattr(self.binding_repo, 'find_all') else 0,
                "expiring_soon_count": len(expiring_soon),
                "expired_count": len(expired),
                "expiring_soon": [
                    {
                        "role": e.role_name,
                        "user": e.grantee_name,
                        "days_left": e.days_until_expiry,
                        "expires": e.expiration_date,
                    }
                    for e in expiring_soon[:10]  # Top 10
                ],
                "expired": [
                    {
                        "role": e.role_name,
                        "user": e.grantee_name,
                        "expired": e.expiration_date,
                    }
                    for e in expired[:10]  # Top 10
                ],
            }

        except AppError as e:
            print(f"❌ Error getting expiration status: {str(e)}")
            return {
                "error": str(e),
            }
