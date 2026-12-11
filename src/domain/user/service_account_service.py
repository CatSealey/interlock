"""Service accounts: registry, interactive-login guard, cost attribution."""

from __future__ import annotations

import logging
from dataclasses import replace
from datetime import datetime, timezone
from typing import Dict, List, Optional

from src.domain.core.contracts import AuditLogger, Result
from src.domain.user.governance_contracts import (
    AUTH_MODE_KEY_PAIR,
    AUTH_MODE_PASSWORD,
    AUTH_MODE_PAT,
    INACTIVITY_SAFEGUARD_CADENCES,
    RISK_CRITICAL,
    RISK_HIGH,
    RISK_LOW,
    RISK_MEDIUM,
    DdlPlanDTO,
    ExecutionOutcomeDTO,
    InteractiveLoginDTO,
    NativeCredentialFactsDTO,
    ServiceAccountDTO,
    ServiceAccountGateway,
    ServiceAccountRegistrationDTO,
    ServiceAccountRegistryRepository,
    ServiceAccountSummaryDTO,
)
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)

OVER_PRIVILEGED_ROLES = frozenset(
    {"ACCOUNTADMIN", "SECURITYADMIN", "SYSADMIN", "USERADMIN", "ORGADMIN"}
)
NON_HUMAN_POLICY_NAME = "SERVICE_PRINCIPAL"


class ServiceAccountService:
    """Registry and guardrails for non-human identities."""

    def __init__(
        self,
        gateway: ServiceAccountGateway,
        registry_repository: ServiceAccountRegistryRepository,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.gateway = gateway
        self.registry_repo = registry_repository
        self.audit_logger = audit_logger

    # ------------------------------------------------------------------
    # INVENTORY
    # ------------------------------------------------------------------

    def get_inventory(self, lookback_days: int = 30) -> Result[List[ServiceAccountDTO]]:
        """Non-human identities merged from the catalog and the registry."""
        try:
            registrations = {
                r.account_name.upper(): r for r in self.registry_repo.find_all()
            }
            logins = {
                login.user_name.upper(): login
                for login in self._interactive_logins(lookback_days)
            }
            credit_usage = self._credit_consumption(lookback_days)

            accounts = [
                self._merge(facts, registrations, logins, credit_usage)
                for facts in self.gateway.list_non_human_identities()
            ]
            accounts.sort(key=lambda a: (-self._risk_rank(a.risk), a.account_name))
            return Result.ok(accounts)
        except AppError as e:
            logger.error("Failed to build service account inventory: %s", e)
            return Result.fail([f"Error building service account inventory: {e}"])

    def get_account(self, account_name: str) -> Result[Optional[ServiceAccountDTO]]:
        """A single service account with its governance findings."""
        try:
            inventory = self.get_inventory()
            if not inventory.success or inventory.value is None:
                return Result.fail(inventory.errors or ["Failed to build inventory"])
            for account in inventory.value:
                if account.account_name.upper() == account_name.upper():
                    return Result.ok(account)
            return Result.ok(None)
        except AppError as e:
            return Result.fail([f"Error retrieving service account: {e}"])

    def get_summary(self, lookback_days: int = 30) -> Result[ServiceAccountSummaryDTO]:
        """Header metrics for the Service Accounts tab."""
        try:
            inventory = self.get_inventory(lookback_days)
            if not inventory.success or inventory.value is None:
                return Result.fail(inventory.errors or ["Failed to build inventory"])
            accounts = inventory.value

            return Result.ok(
                ServiceAccountSummaryDTO(
                    service_principals=len(accounts),
                    key_pair_authenticated=len(
                        [a for a in accounts if a.auth_mode == AUTH_MODE_KEY_PAIR]
                    ),
                    interactive_logins_detected=len(
                        [a for a in accounts if a.last_interactive_login]
                    ),
                    unregistered_owners=len(
                        [a for a in accounts if not a.application_owner]
                    ),
                    over_privileged=len(
                        [a for a in accounts if a.over_privileged_roles]
                    ),
                    total_monthly_credits=round(
                        sum(a.monthly_credit_burn for a in accounts), 2
                    ),
                )
            )
        except AppError as e:
            return Result.fail([f"Error building service account summary: {e}"])

    def get_cost_attribution(self, lookback_days: int = 30) -> Result[Dict[str, float]]:
        """Warehouse credit consumption per service account."""
        try:
            return Result.ok(self._credit_consumption(lookback_days))
        except AppError as e:
            return Result.fail([f"Error retrieving cost attribution: {e}"])

    # ------------------------------------------------------------------
    # REGISTRY
    # ------------------------------------------------------------------

    def register_account(
        self, registration: ServiceAccountRegistrationDTO
    ) -> Result[ServiceAccountRegistrationDTO]:
        """Record the mandatory owner and integration metadata for an account."""
        try:
            errors: List[str] = []
            if not registration.account_name:
                errors.append("Account name is required")
            if not registration.application_owner:
                errors.append("An application owner team email is required")
            elif "@" not in registration.application_owner:
                errors.append("Application owner must be a team email address")
            if not registration.business_unit:
                errors.append("A business unit owner is required")
            if not registration.integration_tool:
                errors.append("The target integration tool is required")
            if errors:
                return Result.fail(errors)

            saved = self.registry_repo.save(
                replace(
                    registration,
                    account_name=registration.account_name.upper(),
                    registered_at=registration.registered_at or self._now(),
                )
            )
            self.audit_logger.log_success(
                action="register_service_account",
                target=saved.account_name,
                details={
                    "owner": saved.application_owner,
                    "tool": saved.integration_tool,
                },
            )
            return Result.ok(saved)
        except AppError as e:
            return Result.fail([f"Error registering service account: {e}"])

    def reassign_owner(
        self, account_name: str, application_owner: str, business_unit: Optional[str] = None
    ) -> Result[ServiceAccountRegistrationDTO]:
        """Move accountability for an account to another team."""
        try:
            existing = self.registry_repo.find_by_id(account_name.upper())
            if existing is None:
                return Result.fail(
                    [f"Service account '{account_name}' is not registered yet"]
                )
            if "@" not in (application_owner or ""):
                return Result.fail(["Application owner must be a team email address"])

            saved = self.registry_repo.save(
                replace(
                    existing,
                    application_owner=application_owner,
                    business_unit=business_unit or existing.business_unit,
                )
            )
            self.audit_logger.log_success(
                action="reassign_service_account_owner",
                target=saved.account_name,
                details={"owner": application_owner},
            )
            return Result.ok(saved)
        except AppError as e:
            return Result.fail([f"Error reassigning application owner: {e}"])

    # ------------------------------------------------------------------
    # REMEDIATION
    # ------------------------------------------------------------------

    def build_remediation_plan(
        self, account_name: str, public_key: Optional[str] = None
    ) -> Result[DdlPlanDTO]:
        """Dry run of the non-human policy enforcement for one account."""
        try:
            account_result = self.get_account(account_name)
            if not account_result.success:
                return Result.fail(account_result.errors or ["Failed to load account"])
            account = account_result.value
            if account is None:
                return Result.fail([f"Service account '{account_name}' not found"])

            statements = []
            warnings: List[str] = []
            blockers: List[str] = []

            if account.user_type.upper() != "SERVICE":
                statements.extend(self.gateway.render_classify_as_service(account_name))
            if account.auth_mode == AUTH_MODE_PASSWORD:
                if public_key:
                    statements.extend(
                        self.gateway.render_convert_to_key_pair(account_name, public_key)
                    )
                else:
                    blockers.append(
                        "An RSA public key is required to convert this account off "
                        "password authentication"
                    )
            if not account.interactive_login_blocked:
                statements.extend(
                    self.gateway.render_block_browser_logins(
                        account_name, NON_HUMAN_POLICY_NAME
                    )
                )
            if account.over_privileged_roles:
                warnings.append(
                    "Over-privileged roles must be replaced with an application-specific "
                    "role in the RBAC page: "
                    + ", ".join(account.over_privileged_roles)
                )
            if not statements and not blockers:
                warnings.append("This account already satisfies the non-human policies.")

            return Result.ok(
                DdlPlanDTO(statements=statements, warnings=warnings, blockers=blockers)
            )
        except AppError as e:
            return Result.fail([f"Error building remediation plan: {e}"])

    def enforce_policies(
        self, account_name: str, public_key: Optional[str] = None
    ) -> Result[ExecutionOutcomeDTO]:
        """Apply classification, key-pair conversion and browser-login blocking."""
        try:
            plan = self.build_remediation_plan(account_name, public_key)
            if not plan.success or plan.value is None:
                return Result.fail(plan.errors or ["Failed to build remediation plan"])
            if plan.value.blockers:
                return Result.fail(plan.value.blockers)
            if not plan.value.statements:
                return Result.ok(ExecutionOutcomeDTO())

            outcome = self.gateway.execute(plan.value.statements)
            if not outcome.is_complete:
                self.audit_logger.log_failure(
                    action="enforce_non_human_policies",
                    target=account_name,
                    errors=outcome.errors or ["Enforcement failed"],
                )
                return Result.fail(outcome.errors or ["Enforcement failed"])

            self.audit_logger.log_success(
                action="enforce_non_human_policies",
                target=account_name,
                details={"statements": len(outcome.executed)},
            )
            return Result.ok(outcome)
        except AppError as e:
            return Result.fail([f"Error enforcing non-human policies: {e}"])

    def block_browser_logins(self, account_name: str) -> Result[ExecutionOutcomeDTO]:
        """Attach the non-human authentication policy to one account."""
        try:
            outcome = self.gateway.execute(
                self.gateway.render_block_browser_logins(
                    account_name, NON_HUMAN_POLICY_NAME
                )
            )
            if not outcome.is_complete:
                return Result.fail(outcome.errors or ["Failed to block browser logins"])
            self.audit_logger.log_success(
                action="block_browser_logins", target=account_name
            )
            return Result.ok(outcome)
        except AppError as e:
            return Result.fail([f"Error blocking browser logins: {e}"])

    def is_protected_from_inactivity_sweep(self, account_name: str) -> Result[bool]:
        """Batch pipelines are exempt from inactivity auto-disable."""
        try:
            registration = self.registry_repo.find_by_id(account_name.upper())
            protected = bool(
                registration and registration.batch_cadence in INACTIVITY_SAFEGUARD_CADENCES
            )
            return Result.ok(protected)
        except AppError as e:
            return Result.fail([f"Error checking inactivity safeguard: {e}"])

    # ------------------------------------------------------------------
    # INTERNALS
    # ------------------------------------------------------------------

    def _merge(
        self,
        facts: NativeCredentialFactsDTO,
        registrations: Dict[str, ServiceAccountRegistrationDTO],
        logins: Dict[str, InteractiveLoginDTO],
        credit_usage: Dict[str, float],
    ) -> ServiceAccountDTO:
        """Combine catalog facts, registry metadata and usage into one row."""
        key = facts.user_name.upper()
        registration = registrations.get(key)
        login = logins.get(key)
        roles = self._granted_roles(facts.user_name)
        over_privileged = [r for r in roles if r.upper() in OVER_PRIVILEGED_ROLES]
        auth_mode = self._auth_mode(facts)

        findings: List[str] = []
        if login:
            findings.append(
                f"Interactive {login.client_application} login on {login.last_login_at}"
            )
        if auth_mode == AUTH_MODE_PASSWORD:
            findings.append("Authenticates with a password instead of a key-pair or PAT")
        if over_privileged:
            findings.append("Holds broad admin roles: " + ", ".join(over_privileged))
        if registration is None or not registration.application_owner:
            findings.append("No application owner registered")

        return ServiceAccountDTO(
            account_name=facts.user_name,
            user_type=facts.user_type,
            auth_mode=auth_mode,
            integration_tool=registration.integration_tool if registration else None,
            application_owner=registration.application_owner if registration else None,
            business_unit=registration.business_unit if registration else None,
            batch_cadence=(
                registration.batch_cadence
                if registration
                else ServiceAccountRegistrationDTO(account_name=key).batch_cadence
            ),
            interactive_login_blocked=login is None and auth_mode != AUTH_MODE_PASSWORD,
            last_interactive_login=login.last_login_at if login else None,
            monthly_credit_burn=round(credit_usage.get(key, 0.0), 2),
            granted_roles=roles,
            over_privileged_roles=over_privileged,
            risk=self._risk(auth_mode, login, over_privileged, registration),
            findings=findings,
            is_registered=registration is not None,
        )

    def _auth_mode(self, facts: NativeCredentialFactsDTO) -> str:
        """The strongest credential the identity actually authenticates with."""
        if facts.has_password:
            return AUTH_MODE_PASSWORD
        if facts.has_rsa_public_key:
            return AUTH_MODE_KEY_PAIR
        if facts.has_pat:
            return AUTH_MODE_PAT
        return AUTH_MODE_KEY_PAIR

    def _risk(
        self,
        auth_mode: str,
        login: Optional[InteractiveLoginDTO],
        over_privileged: List[str],
        registration: Optional[ServiceAccountRegistrationDTO],
    ) -> str:
        """Risk weighting for a non-human identity."""
        if auth_mode == AUTH_MODE_PASSWORD and login is not None:
            return RISK_CRITICAL
        if auth_mode == AUTH_MODE_PASSWORD or over_privileged:
            return RISK_HIGH
        if login is not None or registration is None:
            return RISK_MEDIUM
        return RISK_LOW

    @staticmethod
    def _risk_rank(severity: str) -> int:
        """Execute the risk rank operation."""
        order = (RISK_LOW, RISK_MEDIUM, RISK_HIGH, RISK_CRITICAL)
        return order.index(severity) if severity in order else 0

    def _granted_roles(self, user_name: str) -> List[str]:
        """Roles held by an account; a permission error is not fatal."""
        try:
            return self.gateway.list_granted_roles(user_name)
        except AppError as e:
            logger.warning("Role lookup failed for %s: %s", user_name, e)
            return []

    def _interactive_logins(self, days: int) -> List[InteractiveLoginDTO]:
        """Browser logins by non-human identities."""
        try:
            return self.gateway.list_interactive_logins(days)
        except AppError as e:
            logger.warning("Interactive login lookup failed: %s", e)
            return []

    def _credit_consumption(self, days: int) -> Dict[str, float]:
        """Credits burned per identity over the lookback window."""
        try:
            return {k.upper(): v for k, v in self.gateway.get_credit_consumption(days).items()}
        except AppError as e:
            logger.warning("Credit attribution lookup failed: %s", e)
            return {}

    @staticmethod
    def _now() -> str:
        """Execute the now operation."""
        return datetime.now(timezone.utc).isoformat()
