"""Partner access: sponsors, contract teardown, network isolation, masking checks."""

from __future__ import annotations

import logging
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4

from src.domain.core.contracts import AuditLogger, Result
from src.domain.user.contracts import (
    PartnerAccessDTO,
    PartnerAccessRepository,
    UserRepository,
)
from src.domain.user.governance_contracts import (
    ATTESTATION_INTERVAL_DAYS,
    PARTNER_STATUS_ACTIVE,
    PARTNER_STATUS_EXPIRED,
    PARTNER_STATUS_EXPIRING,
    PARTNER_STATUS_REVOKED,
    RISK_CRITICAL,
    RISK_HIGH,
    RISK_LOW,
    RISK_MEDIUM,
    DdlPlanDTO,
    ExecutionOutcomeDTO,
    PartnerSummaryDTO,
    UserNetworkPolicyGateway,
)
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)

EXPIRY_WARNING_DAYS = 14
DEFAULT_EXTENSION_DAYS = 30


class PartnerAccessService:
    """Governs third-party identities: sponsorship, expiry, network, masking."""

    def __init__(
        self,
        partner_repository: PartnerAccessRepository,
        user_repository: UserRepository,
        gateway: UserNetworkPolicyGateway,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.partner_repo = partner_repository
        self.user_repo = user_repository
        self.gateway = gateway
        self.audit_logger = audit_logger

    # ------------------------------------------------------------------
    # ROSTER
    # ------------------------------------------------------------------

    def get_roster(self) -> Result[List[PartnerAccessDTO]]:
        """Partner accounts with derived status and risk, soonest expiry first."""
        try:
            partners = [self._decorate(p) for p in self.partner_repo.find_all()]
            partners.sort(key=lambda p: p.expiration_date or "9999")
            return Result.ok(partners)
        except AppError as e:
            logger.error("Failed to build partner roster: %s", e)
            return Result.fail([f"Error building partner roster: {e}"])

    def get_summary(self) -> Result[PartnerSummaryDTO]:
        """Header metrics for the Partner Access tab."""
        try:
            roster = self.get_roster()
            if not roster.success or roster.value is None:
                return Result.fail(roster.errors or ["Failed to build partner roster"])
            partners = roster.value
            active = [p for p in partners if p.connection_status != PARTNER_STATUS_REVOKED]

            return Result.ok(
                PartnerSummaryDTO(
                    active_partner_users=len(active),
                    expiring_within_14_days=len(
                        [p for p in active if self._is_expiring(p)]
                    ),
                    unassigned_sponsor=len(
                        [p for p in active if not self._sponsor_email(p)]
                    ),
                    missing_ip_policy=len(
                        [p for p in active if not self._network_policy(p)]
                    ),
                    attestation_overdue=len(
                        [p for p in active if self._attestation_overdue(p)]
                    ),
                    masking_gaps=len([p for p in active if not self._masking_enforced(p)]),
                )
            )
        except AppError as e:
            return Result.fail([f"Error building partner summary: {e}"])

    # ------------------------------------------------------------------
    # PROVISIONING
    # ------------------------------------------------------------------

    def register_partner(
        self,
        user_name: str,
        vendor_organization: str,
        internal_sponsor_email: str,
        contract_expiration_date: str,
        assigned_role: Optional[str] = None,
        allowed_cidr_blocks: Optional[List[str]] = None,
        network_policy_name: Optional[str] = None,
        contract_reference: Optional[str] = None,
        data_masking_enforced: bool = False,
    ) -> Result[PartnerAccessDTO]:
        """Register a partner identity with a mandatory sponsor and end date."""
        try:
            errors: List[str] = []
            if not user_name:
                errors.append("Partner user name is required")
            if not vendor_organization:
                errors.append("Vendor organisation is required")
            if not internal_sponsor_email:
                errors.append("An internal business sponsor is mandatory for partner access")
            if not contract_expiration_date:
                errors.append("A contract expiration date is mandatory for partner access")
            if internal_sponsor_email and not self._sponsor_exists(internal_sponsor_email):
                errors.append(
                    f"Sponsor '{internal_sponsor_email}' is not an active internal identity"
                )
            if errors:
                return Result.fail(errors)

            partner = PartnerAccessDTO(
                partner_id=str(uuid4()),
                partner_name=vendor_organization,
                user_name=user_name,
                partner_type="THIRD_PARTY_VENDOR",
                connection_status=PARTNER_STATUS_ACTIVE,
                expiration_date=contract_expiration_date,
                is_active=True,
                details={
                    "internal_sponsor_email": internal_sponsor_email,
                    "assigned_role": assigned_role,
                    "allowed_cidr_blocks": allowed_cidr_blocks or [],
                    "network_policy_name": network_policy_name,
                    "contract_reference": contract_reference,
                    "data_masking_enforced": data_masking_enforced,
                    "registered_at": self._now(),
                },
            )
            saved = self.partner_repo.save(partner)
            self.audit_logger.log_success(
                action="register_partner_access",
                target=user_name,
                details={
                    "vendor": vendor_organization,
                    "sponsor": internal_sponsor_email,
                    "expires": contract_expiration_date,
                },
            )
            return Result.ok(self._decorate(saved))
        except AppError as e:
            return Result.fail([f"Error registering partner: {e}"])

    # ------------------------------------------------------------------
    # NETWORK ISOLATION
    # ------------------------------------------------------------------

    def build_isolation_plan(self, partner_id: str) -> Result[DdlPlanDTO]:
        """Dry run of the network-perimeter statements for a partner."""
        try:
            partner = self.partner_repo.find_by_id(partner_id)
            if partner is None:
                return Result.fail([f"Partner '{partner_id}' not found"])

            cidrs = self._cidrs(partner)
            policy_name = self._network_policy(partner) or self._default_policy_name(partner)
            blockers: List[str] = []
            if not cidrs:
                blockers.append(
                    "At least one vendor CIDR block is required to isolate partner access"
                )

            statements = []
            if cidrs:
                statements.extend(self.gateway.render_network_policy(policy_name, cidrs))
                statements.extend(
                    self.gateway.render_bind_network_policy(partner.user_name, policy_name)
                )
            return Result.ok(DdlPlanDTO(statements=statements, blockers=blockers))
        except AppError as e:
            return Result.fail([f"Error building isolation plan: {e}"])

    def apply_network_isolation(
        self, partner_id: str, allowed_cidr_blocks: Optional[List[str]] = None
    ) -> Result[PartnerAccessDTO]:
        """Create and bind the partner network policy on the target engine."""
        try:
            partner = self.partner_repo.find_by_id(partner_id)
            if partner is None:
                return Result.fail([f"Partner '{partner_id}' not found"])

            if allowed_cidr_blocks:
                partner = self._with_details(
                    partner, {"allowed_cidr_blocks": allowed_cidr_blocks}
                )

            plan = self.build_isolation_plan(partner_id)
            if not plan.success or plan.value is None:
                return Result.fail(plan.errors or ["Failed to build isolation plan"])
            if plan.value.blockers:
                return Result.fail(plan.value.blockers)

            outcome = self.gateway.execute(plan.value.statements)
            if not outcome.is_complete:
                return Result.fail(outcome.errors or ["Failed to apply network isolation"])

            policy_name = self._network_policy(partner) or self._default_policy_name(partner)
            saved = self.partner_repo.save(
                self._with_details(partner, {"network_policy_name": policy_name})
            )
            self.audit_logger.log_success(
                action="apply_partner_network_isolation",
                target=partner.user_name,
                details={"policy": policy_name},
            )
            return Result.ok(self._decorate(saved))
        except AppError as e:
            return Result.fail([f"Error applying network isolation: {e}"])

    def verify_masking(self, partner_id: str) -> Result[Dict[str, Any]]:
        """Check the partner's role is one bound to masked or row-filtered data."""
        try:
            partner = self.partner_repo.find_by_id(partner_id)
            if partner is None:
                return Result.fail([f"Partner '{partner_id}' not found"])

            assigned_role = self._detail(partner, "assigned_role")
            masked_roles = {r.upper() for r in self.gateway.list_masked_roles()}
            enforced = bool(assigned_role) and str(assigned_role).upper() in masked_roles

            self.partner_repo.save(
                self._with_details(partner, {"data_masking_enforced": enforced})
            )
            return Result.ok(
                {
                    "partner_id": partner_id,
                    "assigned_role": assigned_role,
                    "data_masking_enforced": enforced,
                    "masked_roles": sorted(masked_roles),
                }
            )
        except AppError as e:
            return Result.fail([f"Error verifying masking: {e}"])

    # ------------------------------------------------------------------
    # LIFECYCLE
    # ------------------------------------------------------------------

    def extend_access(
        self, partner_id: str, days: int = DEFAULT_EXTENSION_DAYS
    ) -> Result[PartnerAccessDTO]:
        """Push a contract end date out by a fixed number of days."""
        try:
            partner = self.partner_repo.find_by_id(partner_id)
            if partner is None:
                return Result.fail([f"Partner '{partner_id}' not found"])
            if days <= 0:
                return Result.fail(["Extension must be a positive number of days"])

            base = self._parse(partner.expiration_date) or datetime.now(timezone.utc)
            extended = (base + timedelta(days=days)).isoformat()
            saved = self.partner_repo.save(
                replace(
                    partner,
                    expiration_date=extended,
                    connection_status=PARTNER_STATUS_ACTIVE,
                    is_active=True,
                )
            )
            self.audit_logger.log_success(
                action="extend_partner_access",
                target=partner.user_name,
                details={"days": days, "new_expiry": extended},
            )
            return Result.ok(self._decorate(saved))
        except AppError as e:
            return Result.fail([f"Error extending partner access: {e}"])

    def revoke_access(self, partner_id: str) -> Result[ExecutionOutcomeDTO]:
        """Soft-lock the partner identity immediately."""
        try:
            partner = self.partner_repo.find_by_id(partner_id)
            if partner is None:
                return Result.fail([f"Partner '{partner_id}' not found"])

            outcome = self.gateway.execute(self.gateway.render_disable_user(partner.user_name))
            if not outcome.is_complete:
                return Result.fail(outcome.errors or ["Failed to revoke partner access"])

            self.partner_repo.save(
                replace(
                    partner,
                    connection_status=PARTNER_STATUS_REVOKED,
                    is_active=False,
                )
            )
            self.audit_logger.log_success(
                action="revoke_partner_access", target=partner.user_name
            )
            return Result.ok(outcome)
        except AppError as e:
            return Result.fail([f"Error revoking partner access: {e}"])

    def audit_expirations(self) -> Result[Dict[str, Any]]:
        """Tear down partner accounts whose contract end date has passed."""
        try:
            torn_down: List[str] = []
            warnings: List[str] = []
            errors: List[str] = []

            for partner in self.partner_repo.find_all():
                if partner.connection_status == PARTNER_STATUS_REVOKED:
                    continue
                days = self._days_until(partner.expiration_date)
                if days is None:
                    warnings.append(f"{partner.user_name}: no contract end date recorded")
                    continue
                if days < 0:
                    result = self.revoke_access(partner.partner_id)
                    if result.success:
                        torn_down.append(partner.user_name)
                    else:
                        errors.extend(result.errors or [])
                elif days <= EXPIRY_WARNING_DAYS:
                    warnings.append(f"{partner.user_name}: expires in {days} day(s)")

            self.audit_logger.log_success(
                action="audit_partner_expirations",
                target="ALL",
                details={"torn_down": len(torn_down), "warnings": len(warnings)},
            )
            return Result.ok(
                {"torn_down": torn_down, "warnings": warnings, "errors": errors}
            )
        except AppError as e:
            return Result.fail([f"Error auditing partner expirations: {e}"])

    # ------------------------------------------------------------------
    # SPONSORSHIP
    # ------------------------------------------------------------------

    def record_attestation(
        self, partner_id: str, attested_by: str
    ) -> Result[PartnerAccessDTO]:
        """Record the sponsor's monthly confirmation that access is still needed."""
        try:
            partner = self.partner_repo.find_by_id(partner_id)
            if partner is None:
                return Result.fail([f"Partner '{partner_id}' not found"])
            if not attested_by:
                return Result.fail(["The attesting sponsor must be identified"])

            now = datetime.now(timezone.utc)
            saved = self.partner_repo.save(
                self._with_details(
                    partner,
                    {
                        "last_attestation_at": now.isoformat(),
                        "attestation_due_at": (
                            now + timedelta(days=ATTESTATION_INTERVAL_DAYS)
                        ).isoformat(),
                        "last_attested_by": attested_by,
                    },
                )
            )
            self.audit_logger.log_success(
                action="record_sponsor_attestation",
                target=partner.user_name,
                details={"sponsor": attested_by},
            )
            return Result.ok(self._decorate(saved))
        except AppError as e:
            return Result.fail([f"Error recording attestation: {e}"])

    def reassign_sponsor(
        self, partner_id: str, new_sponsor_email: str
    ) -> Result[PartnerAccessDTO]:
        """Move sponsorship to another active internal identity."""
        try:
            partner = self.partner_repo.find_by_id(partner_id)
            if partner is None:
                return Result.fail([f"Partner '{partner_id}' not found"])
            if not self._sponsor_exists(new_sponsor_email):
                return Result.fail(
                    [f"Sponsor '{new_sponsor_email}' is not an active internal identity"]
                )

            saved = self.partner_repo.save(
                self._with_details(
                    partner,
                    {
                        "internal_sponsor_email": new_sponsor_email,
                        "last_attestation_at": None,
                        "attestation_due_at": self._now(),
                    },
                )
            )
            self.audit_logger.log_success(
                action="reassign_partner_sponsor",
                target=partner.user_name,
                details={"sponsor": new_sponsor_email},
            )
            return Result.ok(self._decorate(saved))
        except AppError as e:
            return Result.fail([f"Error reassigning sponsor: {e}"])

    def find_orphaned_sponsorships(self) -> Result[List[PartnerAccessDTO]]:
        """Partners whose sponsor is missing or no longer active."""
        try:
            orphaned = [
                self._decorate(p)
                for p in self.partner_repo.find_all()
                if p.connection_status != PARTNER_STATUS_REVOKED
                and not self._sponsor_exists(self._sponsor_email(p))
            ]
            return Result.ok(orphaned)
        except AppError as e:
            return Result.fail([f"Error finding orphaned sponsorships: {e}"])

    # ------------------------------------------------------------------
    # INTERNALS
    # ------------------------------------------------------------------

    def _decorate(self, partner: PartnerAccessDTO) -> PartnerAccessDTO:
        """Refresh derived status/risk fields without changing stored intent."""
        if partner.connection_status == PARTNER_STATUS_REVOKED:
            return partner

        days = self._days_until(partner.expiration_date)
        if days is None:
            status = partner.connection_status or PARTNER_STATUS_ACTIVE
        elif days < 0:
            status = PARTNER_STATUS_EXPIRED
        elif days <= EXPIRY_WARNING_DAYS:
            status = PARTNER_STATUS_EXPIRING
        else:
            status = PARTNER_STATUS_ACTIVE

        details = dict(partner.details or {})
        details["days_until_expiry"] = days
        details["risk"] = self._risk(partner, days)
        return replace(partner, connection_status=status, details=details)

    def _risk(self, partner: PartnerAccessDTO, days: Optional[int]) -> str:
        """Risk weighting from sponsorship, perimeter, masking and expiry."""
        if not self._sponsor_email(partner) or not self._masking_enforced(partner):
            return RISK_CRITICAL
        if not self._network_policy(partner):
            return RISK_HIGH
        if days is not None and days <= EXPIRY_WARNING_DAYS:
            return RISK_HIGH if days <= 7 else RISK_MEDIUM
        if self._attestation_overdue(partner):
            return RISK_MEDIUM
        return RISK_LOW

    def _sponsor_exists(self, sponsor_email: Optional[str]) -> bool:
        """Whether the sponsor maps to an enabled internal identity."""
        if not sponsor_email:
            return False
        try:
            for user in self.user_repo.find_all():
                if (user.email or "").lower() == sponsor_email.lower():
                    return user.is_enabled
        except AppError as e:
            logger.warning("Sponsor lookup failed: %s", e)
        return False

    def _with_details(
        self, partner: PartnerAccessDTO, updates: Dict[str, Any]
    ) -> PartnerAccessDTO:
        """Merge governance metadata into the partner record."""
        details = dict(partner.details or {})
        details.update(updates)
        return replace(partner, details=details)

    @staticmethod
    def _detail(partner: PartnerAccessDTO, key: str) -> Optional[object]:
        """Execute the detail operation."""
        return (partner.details or {}).get(key)

    @classmethod
    def _sponsor_email(cls, partner: PartnerAccessDTO) -> Optional[str]:
        """Execute the sponsor email operation."""
        value = cls._detail(partner, "internal_sponsor_email")
        return str(value) if value else None

    @classmethod
    def _network_policy(cls, partner: PartnerAccessDTO) -> Optional[str]:
        """Execute the network policy operation."""
        value = cls._detail(partner, "network_policy_name")
        return str(value) if value else None

    @classmethod
    def _masking_enforced(cls, partner: PartnerAccessDTO) -> bool:
        """Execute the masking enforced operation."""
        return bool(cls._detail(partner, "data_masking_enforced"))

    @classmethod
    def _cidrs(cls, partner: PartnerAccessDTO) -> List[str]:
        """Execute the cidrs operation."""
        value = cls._detail(partner, "allowed_cidr_blocks")
        if isinstance(value, list):
            return [str(v) for v in value if v]
        return []

    @classmethod
    def _attestation_overdue(cls, partner: PartnerAccessDTO) -> bool:
        """Execute the attestation overdue operation."""
        due = cls._detail(partner, "attestation_due_at")
        if not due:
            return True
        days = cls._days_until(str(due))
        return days is not None and days < 0

    def _is_expiring(self, partner: PartnerAccessDTO) -> bool:
        """Execute the is expiring operation."""
        days = self._days_until(partner.expiration_date)
        return days is not None and 0 <= days <= EXPIRY_WARNING_DAYS

    @staticmethod
    def _default_policy_name(partner: PartnerAccessDTO) -> str:
        """A deterministic policy name derived from the vendor organisation."""
        vendor = "".join(
            ch if ch.isalnum() else "_" for ch in (partner.partner_name or "PARTNER")
        ).upper()
        return f"PARTNER_{vendor}_IP"

    @staticmethod
    def _parse(value: Optional[str]) -> Optional[datetime]:
        """Execute the parse operation."""
        if not value:
            return None
        try:
            parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except ValueError:
            return None
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)

    @classmethod
    def _days_until(cls, value: Optional[str]) -> Optional[int]:
        """Execute the days until operation."""
        parsed = cls._parse(value)
        if parsed is None:
            return None
        return (parsed - datetime.now(timezone.utc)).days

    @staticmethod
    def _now() -> str:
        """Execute the now operation."""
        return datetime.now(timezone.utc).isoformat()
