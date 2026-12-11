"""Service Principal Service - Business logic orchestration for non-human accounts"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from src.domain.core.contracts import Result, AuditLogger
from src.domain.auth_network.contracts import ServicePrincipalDTO, ServicePrincipalRepository
from src.domain.auth_network.execution_contracts import AuthNetworkExecutionGateway
from src.domain.auth_network.ddl_generators import generate_rotate_key_pair, generate_clear_key_pair
from src.domain.auth_network.validators import AuthNetworkValidator
from src.domain.core.exceptions import AppError


class ServicePrincipalService:
    """
    Service for service principal / key-pair governance.

    Single Responsibility: Discover service accounts, track key age, and
    orchestrate zero-downtime RSA key rotation.
    """

    def __init__(
        self,
        service_principal_repository: ServicePrincipalRepository,
        gateway: AuthNetworkExecutionGateway,
        validator: AuthNetworkValidator,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.sp_repo = service_principal_repository
        self.gateway = gateway
        self.validator = validator
        self.audit = audit_logger

    def list_service_principals(self) -> Result[List[ServicePrincipalDTO]]:
        """Discover service accounts from the provider, enriched with owner registry data."""
        try:
            raw_users = self.gateway.list_users()
        except AppError as e:
            error_msg = f"Failed to fetch service principals: {str(e)}"
            self.audit.log_failure("LIST_SERVICE_PRINCIPALS", "all", [error_msg])
            return Result[List[ServicePrincipalDTO]](success=False, errors=[error_msg])

        registered = {sp.service_account_id: sp for sp in self.sp_repo.find_all()}
        principals = [
            self._classify(row, registered.get(str(row.get("name") or row.get("NAME") or "")))
            for row in raw_users
            if str(row.get("type") or row.get("TYPE") or "").upper() == "SERVICE"
        ]

        self.audit.log_success("LIST_SERVICE_PRINCIPALS", "all")
        return Result[List[ServicePrincipalDTO]](success=True, value=principals)

    def _classify(
        self, row: Dict[str, Any], registered: Optional[ServicePrincipalDTO]
    ) -> ServicePrincipalDTO:
        """Combine live provider state with registered owner metadata."""
        account_id = str(row.get("name") or row.get("NAME") or "")
        has_rsa_key = bool(row.get("has_rsa_public_key") or row.get("HAS_RSA_PUBLIC_KEY"))
        has_secondary_key = bool(row.get("has_rsa_public_key_2") or row.get("HAS_RSA_PUBLIC_KEY_2"))
        key_age_days = self._key_age_days(row)
        rotation_status = self.validator.determine_rotation_status(key_age_days)

        return ServicePrincipalDTO(
            service_account_id=account_id,
            owner_email=registered.owner_email if registered else None,
            auth_type="KEY_PAIR" if has_rsa_key else "PASSWORD",
            key_age_days=key_age_days,
            rotation_status=rotation_status,
            has_secondary_key=has_secondary_key,
        )

    @staticmethod
    def _key_age_days(row: Dict[str, Any]) -> int:
        """Compute key age in days from a SHOW USERS last-key-rotation timestamp."""
        rotated_at = row.get("rsa_public_key_fp_last_set") or row.get("RSA_PUBLIC_KEY_FP_LAST_SET")
        if not rotated_at:
            return 0
        try:
            parsed = datetime.fromisoformat(str(rotated_at).replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return max(0, (datetime.now(timezone.utc) - parsed).days)
        except ValueError:
            return 0

    def register(self, service_principal: ServicePrincipalDTO) -> Result[ServicePrincipalDTO]:
        """Register a service principal's owner/business metadata."""
        if not service_principal.service_account_id:
            error_msg = "Service account ID is required"
            self.audit.log_failure("REGISTER_SERVICE_PRINCIPAL", "unknown", [error_msg])
            return Result[ServicePrincipalDTO](success=False, errors=[error_msg])

        if not service_principal.owner_email:
            error_msg = "Owner email is required for service principal registration"
            self.audit.log_failure(
                "REGISTER_SERVICE_PRINCIPAL", service_principal.service_account_id, [error_msg]
            )
            return Result[ServicePrincipalDTO](success=False, errors=[error_msg])

        try:
            saved = self.sp_repo.save(service_principal)
        except AppError as e:
            error_msg = f"Failed to register service principal: {str(e)}"
            self.audit.log_failure(
                "REGISTER_SERVICE_PRINCIPAL", service_principal.service_account_id, [error_msg]
            )
            return Result[ServicePrincipalDTO](success=False, errors=[error_msg])

        self.audit.log_success("REGISTER_SERVICE_PRINCIPAL", service_principal.service_account_id)
        return Result[ServicePrincipalDTO](success=True, value=saved)

    def rotate_key_pair(self, account_id: str, public_key_pem: str) -> Result[ServicePrincipalDTO]:
        """
        Rotate a service principal's RSA key pair with zero downtime:
        stage the new key in slot 2, leaving the existing primary key intact
        until the caller confirms client applications have cut over.
        """
        try:
            ddl = generate_rotate_key_pair(account_id, public_key_pem, slot=2)
            success = self.gateway.rotate_key_pair(ddl)
        except (AppError, ValueError) as e:
            error_msg = f"Failed to rotate key pair for {account_id}: {str(e)}"
            self.audit.log_failure("ROTATE_KEY_PAIR", account_id, [error_msg])
            return Result[ServicePrincipalDTO](success=False, errors=[error_msg])

        if not success:
            error_msg = f"Key rotation DDL failed for {account_id}"
            self.audit.log_failure("ROTATE_KEY_PAIR", account_id, [error_msg])
            return Result[ServicePrincipalDTO](success=False, errors=[error_msg])

        existing = self.sp_repo.find_by_id(account_id)
        updated = ServicePrincipalDTO(
            service_account_id=account_id,
            owner_email=existing.owner_email if existing else None,
            auth_type="KEY_PAIR",
            key_age_days=0,
            rotation_status="CURRENT",
            has_secondary_key=True,
        )
        saved = self.sp_repo.save(updated)

        self.audit.log_success("ROTATE_KEY_PAIR", account_id)
        return Result[ServicePrincipalDTO](success=True, value=saved)

    def clear_primary_key(self, account_id: str) -> Result[bool]:
        """Complete a zero-downtime rotation by clearing the old primary key."""
        try:
            ddl = generate_clear_key_pair(account_id, slot=1)
            success = self.gateway.rotate_key_pair(ddl)
        except (AppError, ValueError) as e:
            error_msg = f"Failed to clear primary key for {account_id}: {str(e)}"
            self.audit.log_failure("CLEAR_PRIMARY_KEY", account_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        if not success:
            error_msg = f"Clear primary key DDL failed for {account_id}"
            self.audit.log_failure("CLEAR_PRIMARY_KEY", account_id, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        self.audit.log_success("CLEAR_PRIMARY_KEY", account_id)
        return Result[bool](success=True, value=True)
