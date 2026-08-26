"""User Management Service - Orchestrates user and policy workflows

Error handling contract for this layer:

* ``Result.fail`` reports *expected* business outcomes - validation failures,
  guardrail refusals, a missing record. Callers are meant to branch on these.
* Infrastructure failures are not caught. Repositories raise typed
  ``AppError`` subclasses that carry their own status code, and those propagate
  to the API's central handler. Wrapping them in ``Result.fail([str(e)])`` used
  to flatten a 503 outage and a 403 privilege error into an indistinguishable
  500 with the driver's text pasted into the message.
* Where an audit trail must record the failure, the error is caught by its
  specific type, logged, and re-raised - never swallowed.
"""

from typing import Any, List, Optional, Dict
from uuid import uuid4
from datetime import datetime
import streamlit as st
from src.domain.user.models import UserDefinition, AuthenticationPolicy
from src.domain.core.contracts import Result
from src.domain.core.exceptions import (
    AppError,
    GovernanceViolationError,
    ResourceNotFoundError,
)
from src.domain.user.contracts import (
    UserRepository,
    AuthPolicyRepository,
    PartnerAccessRepository,
    UserCredentialRepository,
    SCIMRepository,
    UserValidator,
    UserDTO,
    AuthPolicyDTO,
    PartnerAccessDTO,
    UserCredentialDTO,
    SCIMActivityDTO,
)
from src.domain.core.contracts import AuditLogger


class UserService:
    """Service orchestrating user and authentication policy workflows"""

    def __init__(
        self,
        user_repository: UserRepository,
        auth_policy_repository: AuthPolicyRepository,
        partner_repository: PartnerAccessRepository,
        credential_repository: UserCredentialRepository,
        scim_repository: SCIMRepository,
        validator: UserValidator,
        audit_logger: AuditLogger,
        settings_service: Optional[Any] = None,
    ) -> None:
        """Initialize the component."""
        self.user_repo = user_repository
        self.auth_policy_repo = auth_policy_repository
        self.partner_repo = partner_repository
        self.credential_repo = credential_repository
        self.scim_repo = scim_repository
        self.validator = validator
        self.audit_logger = audit_logger
        self.settings_service = settings_service

    # =========================================================================
    # USER MANAGEMENT
    # =========================================================================

    def create_user(self, user_dto: UserDTO, break_glass: bool = False) -> Result[UserDTO]:
        """Create new user"""
        try:
            # Check if SCIM is enabled
            if self.is_scim_enabled() and not break_glass:
                raise GovernanceViolationError(
                    "Manual provisioning is restricted when SCIM is enabled.",
                    guardrail="SCIM_MANAGED_IDENTITY",
                    remediation=(
                        "Provision through the identity provider, or retry in "
                        "break-glass mode."
                    ),
                    details={"user_name": user_dto.user_name},
                )

            user = UserDefinition(
                user_name=user_dto.user_name,
                user_type=user_dto.user_type,
                email=user_dto.email,
                login_name=user_dto.login_name,
                display_name=user_dto.display_name,
                first_name=user_dto.first_name,
                last_name=user_dto.last_name,
                description=user_dto.description,
                compliance_profile=user_dto.compliance_profile or "STANDARD_USER",
                default_warehouse=user_dto.default_warehouse,
                default_namespace=user_dto.default_namespace,
                default_role=user_dto.default_role,
                default_secondary_roles=user_dto.default_secondary_roles,
                mins_to_bypass_mfa=user_dto.mins_to_bypass_mfa,
                must_change_password=user_dto.must_change_password or False
            )

            errors = self.validator.validate_user(user)
            if errors:
                self.audit_logger.log_failure(
                    action="create_user",
                    target=user.user_name,
                    errors=errors,
                )
                return Result.fail(errors)

            user_dto.compliance_profile = user.compliance_profile
            saved = self.user_repo.save(user_dto)

            # --- PARITY FIX: Actually provision in Snowflake ---
            # A failure here is deliberately tolerated: the governance record is
            # already written, and the operator is told native provisioning
            # needs a manual follow-up. Catching AppError specifically means an
            # unexpected bug still surfaces rather than being recorded as
            # "Manual Action Required".
            native_error: Optional[AppError] = None
            try:
                self.user_repo.provision_native_user(saved)
            except AppError as err:
                native_error = err
            # ----------------------------------------------------

            # Determine if this was a SCIM override
            is_scim = self.is_scim_enabled()
            source = "INTERLOCK_INTERNAL"
            if native_error is None:
                details = (
                    "User created via Interlock Governance - "
                    "Native Provisioning: Success"
                )
            else:
                details = (
                    "User created via Interlock Governance - Native "
                    f"Provisioning: Manual Action Required ({native_error.error_code})"
                )

            if is_scim:
                source = "MANUAL_OVERRIDE"
                details = f"[BREAKGLASS] {details}"

            # Log SCIM activity for transparency
            self.scim_repo.log_activity(SCIMActivityDTO(
                id=str(uuid4()),
                event_type="USER_CREATED",
                user_name=saved.user_name,
                status="SUCCESS" if native_error is None else "WARNING",
                timestamp=datetime.now().isoformat(),
                details=details,
                source=source
            ))

            self.audit_logger.log_success(
                action="create_user",
                target=saved.user_name,
                details={"user_type": saved.user_type, "profile": saved.compliance_profile},
            )

            return Result.ok(saved)

        except AppError as err:
            # Record the attempt in the audit trail, then let the typed error
            # reach the API boundary with its status code intact.
            self.audit_logger.log_failure(
                action="create_user",
                target=user_dto.user_name,
                errors=[err.message],
            )
            raise

    def update_user(self, user_dto: UserDTO) -> Result[UserDTO]:
        """Update existing user"""
        try:
            user = UserDefinition(
                user_name=user_dto.user_name,
                user_type=user_dto.user_type,
                email=user_dto.email,
                display_name=user_dto.display_name,
                description=user_dto.description,
                compliance_profile=user_dto.compliance_profile or "STANDARD_USER"
            )

            errors = self.validator.validate_user(user)
            if errors:
                self.audit_logger.log_failure(
                    action="update_user",
                    resource=user.user_name,
                    reason=" | ".join(errors),
                )
                return Result.fail(errors)

            saved = self.user_repo.save(user_dto)

            # Determine if this was a SCIM override
            is_scim = self.is_scim_enabled()
            source = "INTERLOCK_INTERNAL"
            details = "User attributes updated via Interlock Governance"

            if is_scim:
                source = "MANUAL_OVERRIDE"
                details = f"[BREAKGLASS] {details}"

            self.scim_repo.log_activity(SCIMActivityDTO(
                id=str(uuid4()),
                event_type="USER_UPDATED",
                user_name=saved.user_name,
                status="SUCCESS",
                timestamp=datetime.now().isoformat(),
                details=details,
                source=source
            ))

            self.audit_logger.log_success(
                action="update_user",
                resource=saved.user_name,
                details={"message": "User updated"},
            )

            return Result.ok(saved)

        except AppError as err:
            self.audit_logger.log_failure(
                action="update_user",
                resource=user_dto.user_name,
                reason=err.message,
            )
            raise

    def get_all_users(self) -> Result[List[UserDTO]]:
        """Get all users (Merges Defined Profiles with Native Snowflake Users)"""
        # 1. Get governance definitions (from our control table)
        defined_users = {u.user_name.upper(): u for u in self.user_repo.find_all()}

        # 2. Get native Snowflake users (from the catalog)
        native_users = self.user_repo.find_native_users()

        # 3. Merge them
        final_users = []
        seen_names = set()

        for native in native_users:
            name_key = native.user_name.upper()
            if name_key in defined_users:
                # Enrich native user with our governance metadata
                defined = defined_users[name_key]
                native.compliance_profile = defined.compliance_profile
                native.description = defined.description
                native.user_type = defined.user_type

            final_users.append(native)
            seen_names.add(name_key)

        # Add defined users that don't exist in Snowflake yet (Orphaned/Pending)
        for name, defined in defined_users.items():
            if name not in seen_names:
                final_users.append(defined)

        return Result.ok(final_users)

    def get_user(self, user_name: str) -> Result[Optional[UserDTO]]:
        """Get user by name"""
        return Result.ok(self.user_repo.find_by_id(user_name))

    def get_users_by_type(self, user_type: str) -> Result[List[UserDTO]]:
        """Get users by type"""
        return Result.ok(self.user_repo.find_by_type(user_type))

    def disable_user(self, user_name: str) -> Result[None]:
        """Disable user"""
        try:
            user = self.user_repo.find_by_id(user_name)
            if not user:
                raise ResourceNotFoundError("User", user_name)

            # Update user to disabled status
            disabled_user = UserDTO(
                user_name=user.user_name,
                user_type=user.user_type,
                email=user.email,
                display_name=user.display_name,
                description=user.description,
                is_enabled=False,
            )

            self.user_repo.save(disabled_user)

            # Determine if this was a SCIM override
            is_scim = self.is_scim_enabled()
            source = "INTERLOCK_INTERNAL"
            details = "User disabled/offboarded via Interlock Governance"

            if is_scim:
                source = "MANUAL_OVERRIDE"
                details = f"[BREAKGLASS] {details}"

            self.scim_repo.log_activity(SCIMActivityDTO(
                id=str(uuid4()),
                event_type="USER_DEPROVISIONED",
                user_name=user_name,
                status="SUCCESS",
                timestamp=datetime.now().isoformat(),
                details=details,
                source=source
            ))

            self.audit_logger.log_success(
                action="disable_user",
                resource=user_name,
                details={"action": "User disabled"},
            )

            return Result.ok(None)

        except AppError as err:
            self.audit_logger.log_failure(
                action="disable_user",
                resource=user_name,
                reason=err.message,
            )
            raise

    # =========================================================================
    # AUTHENTICATION POLICY MANAGEMENT
    # =========================================================================

    def assign_auth_policy(self, policy_dto: AuthPolicyDTO) -> Result[AuthPolicyDTO]:
        """Assign authentication policy to user"""
        try:
            policy_id = policy_dto.policy_id or str(uuid4())

            policy = AuthenticationPolicy(
                policy_id=policy_id,
                user_name=policy_dto.user_name,
                policy_type=policy_dto.policy_type,
                description=policy_dto.description,
                requires_mfa=policy_dto.requires_mfa,
                requires_sso=policy_dto.requires_sso,
                ip_restricted=policy_dto.ip_restricted,
                allowed_ips=policy_dto.allowed_ips,
            )

            errors = self.validator.validate_policy(policy)
            if errors:
                self.audit_logger.log_failure(
                    action="assign_policy",
                    resource=f"{policy.user_name}:{policy_id}",
                    reason=" | ".join(errors),
                )
                return Result.fail(errors)

            # Update DTO with generated ID
            saved_dto = AuthPolicyDTO(
                policy_id=policy_id,
                user_name=policy_dto.user_name,
                policy_type=policy_dto.policy_type,
                description=policy_dto.description,
                requires_mfa=policy_dto.requires_mfa,
                requires_sso=policy_dto.requires_sso,
                ip_restricted=policy_dto.ip_restricted,
                allowed_ips=policy_dto.allowed_ips,
            )

            saved = self.auth_policy_repo.save(saved_dto)

            self.audit_logger.log_success(
                action="assign_policy",
                resource=f"{saved.user_name}:{saved.policy_id}",
                details={"message": f"Policy assigned: {saved.policy_type}"},
            )

            return Result.ok(saved)

        except AppError as err:
            self.audit_logger.log_failure(
                action="assign_policy",
                resource=f"{policy_dto.user_name}:{policy_dto.policy_id}",
                reason=err.message,
            )
            raise

    def get_user_policies(self, user_name: str) -> Result[List[AuthPolicyDTO]]:
        """Get all policies for a user"""
        return Result.ok(self.auth_policy_repo.find_by_user(user_name))

    def get_all_policies(self) -> Result[List[AuthPolicyDTO]]:
        """Get all authentication policies"""
        return Result.ok(self.auth_policy_repo.find_all())

    def remove_policy(self, policy_id: str) -> Result[None]:
        """Remove authentication policy"""
        try:
            if not self.auth_policy_repo.delete(policy_id):
                raise ResourceNotFoundError("Authentication policy", policy_id)

            self.audit_logger.log_success(
                action="remove_policy",
                resource=policy_id,
                details={"action": "Policy removed"},
            )
            return Result.ok(None)
        except AppError as err:
            self.audit_logger.log_failure(
                action="remove_policy",
                resource=policy_id,
                reason=err.message,
            )
            raise

    def get_active_partnerships(self) -> Result[List[PartnerAccessDTO]]:
        """Get all active partner/contractor access grants"""
        return Result.ok(self.partner_repo.find_all())

    def get_partner_access(self, user_name: str) -> Result[List[PartnerAccessDTO]]:
        """Get partner access for a user"""
        return Result.ok(self.partner_repo.find_by_user(user_name))

    def create_partner_access(self, dto: PartnerAccessDTO) -> Result[PartnerAccessDTO]:
        """Grant partner access"""
        saved = self.partner_repo.save(dto)
        self.audit_logger.log_success(
            action="create_partner_access",
            resource=f"{dto.user_name}:{dto.partner_name}",
            details={"partner_type": dto.partner_type}
        )
        return Result.ok(saved)

    # =========================================================================
    # CREDENTIAL MANAGEMENT
    # =========================================================================

    def get_user_credentials(self, user_name: str) -> Result[List[UserCredentialDTO]]:
        """Get credentials for a user"""
        return Result.ok(self.credential_repo.find_by_user(user_name))

    def rotate_credential(self, user_name: str, credential_id: str) -> Result[None]:
        """Flag credential for rotation"""
        # Logic would normally involve Snowflake secondary key rotation
        self.audit_logger.log_success(
            action="rotate_credential",
            resource=f"{user_name}:{credential_id}",
            details={"user_name": user_name, "status": "rotation_flagged"}
        )
        return Result.ok(None)

    # =========================================================================
    # SCIM & SYNC MONITORING
    # =========================================================================

    def get_scim_activity(self, limit: int = 10) -> Result[List[SCIMActivityDTO]]:
        """Get recent SCIM activity logs"""
        return Result.ok(self.scim_repo.find_recent_activity(limit))

    def is_scim_enabled(self) -> bool:
        """Check if SCIM is enabled in the environment.

        The two mock overrides are developer conveniences, so a failure to read
        either one falls through to the real account check rather than
        propagating. The account check itself is *not* guarded: it decides
        whether manual provisioning is permitted, and a swallowed failure there
        would open that guardrail during an outage.
        """
        # 1. Check persistent settings (database-backed)
        if self.settings_service:
            try:
                all_settings = self.settings_service.get_all_settings()
                if all_settings.get('mock_scim_enabled') is True:
                    return True
            except (AppError, AttributeError, KeyError, TypeError):
                # Settings are unavailable or malformed; fall through to the
                # authoritative account check below.
                pass

        # 2. Testing/Mock Override for Streamlit Session State (legacy/local)
        try:
            if st.session_state.get('mock_scim_enabled', False):
                return True
        except (ImportError, AttributeError, RuntimeError):
            # Not running under Streamlit, or no script run context.
            pass

        return self.scim_repo.is_scim_enabled()

    def offboard_user(
        self, user_name: str, offboarding_date: Any, reason: str) -> Result[Dict[str, Any]]:
        """
        Orchestrate user offboarding.
        Disables the user account and logs the event.
        Note: Role revocation is handled by the OffboardingService separately in hybrid mode.
        """
        # 1. Disable the user account
        result = self.disable_user(user_name)
        if not result.success:
            return Result.fail(result.errors or ["Failed to disable user"])

        # 2. Log SCIM activity if applicable
        is_scim = self.is_scim_enabled()
        self.scim_repo.log_activity(SCIMActivityDTO(
            id=str(uuid4()),
            event_type="USER_OFFBOARDED_LOCAL",
            user_name=user_name,
            status="SUCCESS",
            timestamp=datetime.now().isoformat(),
            details=(
                f"User offboarded via InterLock. Reason: {reason}. "
                f"SCIM Mode: {is_scim}"
            ),
            source="INTERLOCK_INTERNAL"
        ))

        offboarded_on = (
            offboarding_date.isoformat()
            if hasattr(offboarding_date, 'isoformat')
            else str(offboarding_date)
        )
        return Result.ok({
            "user_name": user_name,
            "status": "Disabled",
            "offboarding_date": offboarded_on,
        })

    def log_scim_activity(self, dto: SCIMActivityDTO) -> Result[SCIMActivityDTO]:
        """Log new SCIM activity"""
        return Result.ok(self.scim_repo.log_activity(dto))


    def get_scim_health(self) -> Result[Dict[str, Any]]:
        """Get SCIM health metrics from recent activity"""
        # Determine health based on the presence of recent activity
        activity = self.scim_repo.find_recent_activity(limit=100)

        if not activity:
            return Result.ok({
                "status": "Inactive",
                "last_sync": None,
                "users_syncing": 0,
                "group_mappings": 0,
                "errors": []
            })

        # If we have activity, calculate metrics relative to the data
        return Result.ok({
            "status": "Healthy",
            "last_sync": activity[0].timestamp,
            "users_syncing": len({a.user_name for a in activity}),
            "group_mappings": 0, # Placeholders for now
            "errors": []
        })
