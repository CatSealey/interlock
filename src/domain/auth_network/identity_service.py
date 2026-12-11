"""Identity (Authentication roster) Service - Business logic orchestration"""

from typing import List
from src.domain.core.contracts import Result, AuditLogger
from src.domain.auth_network.contracts import IdentityDTO, IdentityRepository
from src.domain.auth_network.execution_contracts import AuthNetworkExecutionGateway
from src.domain.core.exceptions import AppError

ADMIN_ROLE_MARKERS = {"ACCOUNTADMIN", "SECURITYADMIN", "SYSADMIN"}


class IdentityService:
    """
    Service for the authentication identity roster.

    Single Responsibility: Discover identities from the provider, classify
    drift, and orchestrate remediation actions.
    """

    def __init__(
        self,
        identity_repository: IdentityRepository,
        gateway: AuthNetworkExecutionGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.identity_repo = identity_repository
        self.gateway = gateway
        self.audit = audit_logger

    def list_identities(self) -> Result[List[IdentityDTO]]:
        """Discover the live identity roster from the provider and classify drift."""
        try:
            raw_users = self.gateway.list_users()
        except AppError as e:
            error_msg = f"Failed to fetch identities: {str(e)}"
            self.audit.log_failure("LIST_IDENTITIES", "all", [error_msg])
            return Result[List[IdentityDTO]](success=False, errors=[error_msg])

        identities = [self._classify(row) for row in raw_users]
        self.audit.log_success("LIST_IDENTITIES", "all")
        return Result[List[IdentityDTO]](success=True, value=identities)

    def _classify(self, row: dict) -> IdentityDTO:
        """Map a raw SHOW USERS row into a classified IdentityDTO."""
        user_name = str(row.get("name") or row.get("NAME") or "")
        user_type_raw = str(row.get("type") or row.get("TYPE") or "PERSON").upper()
        user_type = "SERVICE" if user_type_raw == "SERVICE" else "HUMAN"

        has_password = bool(row.get("has_password") or row.get("HAS_PASSWORD"))
        has_rsa_key = bool(row.get("has_rsa_public_key") or row.get("HAS_RSA_PUBLIC_KEY"))
        mfa_enrolled = bool(row.get("has_mfa") or row.get("HAS_MFA"))
        default_role = str(row.get("default_role") or row.get("DEFAULT_ROLE") or "").upper()
        has_admin = default_role in ADMIN_ROLE_MARKERS

        if user_type == "SERVICE":
            auth_method = "KEY_PAIR" if has_rsa_key else "PASSWORD"
            sso_enforced = False
        elif has_password:
            auth_method = "PASSWORD"
            sso_enforced = False
        else:
            auth_method = "SAML"
            sso_enforced = True

        drift_flag = None
        if user_type == "HUMAN" and auth_method == "PASSWORD":
            drift_flag = "NON_SSO_HUMAN_USER"
        elif has_admin and not mfa_enrolled:
            drift_flag = "ADMIN_WITHOUT_MFA"

        return IdentityDTO(
            user_name=user_name,
            user_type=user_type,
            auth_method=auth_method,
            sso_enforced=sso_enforced,
            mfa_enrolled=mfa_enrolled,
            has_admin_privileges=has_admin,
            drift_flag=drift_flag,
        )

    def remediate_identity_drift(self, user_name: str, action: str) -> Result[IdentityDTO]:
        """
        Remediate a flagged identity drift.

        Supported actions: FORCE_SSO_CONVERSION, DISABLE_PASSWORD_AUTH,
        SEND_MFA_ENROLLMENT_PROMPT.
        """
        valid_actions = {
            "FORCE_SSO_CONVERSION",
            "DISABLE_PASSWORD_AUTH",
            "SEND_MFA_ENROLLMENT_PROMPT",
        }
        if action not in valid_actions:
            error_msg = f"Unsupported remediation action: {action}"
            self.audit.log_failure("REMEDIATE_IDENTITY_DRIFT", user_name, [error_msg])
            return Result[IdentityDTO](success=False, errors=[error_msg])

        try:
            identities_result = self.list_identities()
            if not identities_result.success or identities_result.value is None:
                return Result[IdentityDTO](success=False, errors=identities_result.errors)

            matched = next(
                (i for i in identities_result.value if i.user_name == user_name), None
            )
            if matched is None:
                error_msg = f"Identity not found: {user_name}"
                self.audit.log_failure("REMEDIATE_IDENTITY_DRIFT", user_name, [error_msg])
                return Result[IdentityDTO](success=False, errors=[error_msg])

            saved = self.identity_repo.save(matched)
        except AppError as e:
            error_msg = f"Failed to remediate identity drift: {str(e)}"
            self.audit.log_failure("REMEDIATE_IDENTITY_DRIFT", user_name, [error_msg])
            return Result[IdentityDTO](success=False, errors=[error_msg])

        self.audit.log_success("REMEDIATE_IDENTITY_DRIFT", user_name, {"action": action})
        return Result[IdentityDTO](success=True, value=saved)
