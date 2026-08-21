"""Credential governance: roster, dual-key rotation, PAT ceilings, MFA audit."""

from __future__ import annotations

import logging
from dataclasses import replace
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4

from src.domain.core.contracts import AuditLogger, Result
from src.domain.user.contracts import UserCredentialDTO, UserCredentialRepository
from src.domain.user.governance_contracts import (
    CREDENTIAL_TYPE_KEY_PAIR,
    CREDENTIAL_TYPE_PASSWORD,
    CREDENTIAL_TYPE_PAT,
    RISK_CRITICAL,
    RISK_HIGH,
    RISK_LOW,
    RISK_MEDIUM,
    ROTATION_STAGE_COMPLETED,
    ROTATION_STAGE_NOT_STARTED,
    ROTATION_STAGE_STAGED,
    ROTATION_STAGE_VERIFIED,
    ROTATION_STATUS_CURRENT,
    ROTATION_STATUS_DUE_SOON,
    ROTATION_STATUS_NO_MFA,
    ROTATION_STATUS_OVERDUE,
    CredentialHealthSummaryDTO,
    CredentialPolicyDTO,
    CredentialRosterEntryDTO,
    DdlPlanDTO,
    ExecutionOutcomeDTO,
    KeyRotationDTO,
    KeyRotationRepository,
    NativeCredentialFactsDTO,
    UserCredentialGateway,
)
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class CredentialGovernanceService:
    """Audits credential health and drives zero-downtime key rotation."""

    def __init__(
        self,
        gateway: UserCredentialGateway,
        rotation_repository: KeyRotationRepository,
        credential_repository: UserCredentialRepository,
        audit_logger: AuditLogger,
        policy: Optional[CredentialPolicyDTO] = None,
    ) -> None:
        """Initialize the component."""
        self.gateway = gateway
        self.rotation_repo = rotation_repository
        self.credential_repo = credential_repository
        self.audit_logger = audit_logger
        self.policy = policy or CredentialPolicyDTO()

    # ------------------------------------------------------------------
    # ROSTER & HEALTH
    # ------------------------------------------------------------------

    def get_policy(self) -> Result[CredentialPolicyDTO]:
        """The corporate credential ceilings currently enforced."""
        return Result.ok(self.policy)

    def get_roster(self) -> Result[List[CredentialRosterEntryDTO]]:
        """Every credential across all identities, riskiest first."""
        try:
            entries: List[CredentialRosterEntryDTO] = []
            for facts in self.gateway.describe_all_credentials():
                entries.extend(self._entries_for(facts))
            entries.extend(self._registered_pat_entries())
            entries.sort(key=lambda e: self._risk_rank(e.risk_severity), reverse=True)
            return Result.ok(entries)
        except AppError as e:
            logger.error("Failed to build credential roster: %s", e)
            return Result.fail([f"Error building credential roster: {e}"])

    def get_health_summary(self) -> Result[CredentialHealthSummaryDTO]:
        """Header metrics derived from the roster."""
        try:
            roster_result = self.get_roster()
            if not roster_result.success or roster_result.value is None:
                return Result.fail(roster_result.errors or ["Failed to build roster"])
            roster = roster_result.value

            key_pairs = [e for e in roster if e.credential_type == CREDENTIAL_TYPE_KEY_PAIR]
            pats = [e for e in roster if e.credential_type == CREDENTIAL_TYPE_PAT]
            passwords = [e for e in roster if e.credential_type == CREDENTIAL_TYPE_PASSWORD]
            overdue = [e for e in key_pairs if e.rotation_status == ROTATION_STATUS_OVERDUE]
            expiring = [e for e in pats if e.rotation_status != ROTATION_STATUS_CURRENT]
            rotatable = len(key_pairs) + len(pats)
            compliant = rotatable - len(overdue) - len(expiring)

            return Result.ok(
                CredentialHealthSummaryDTO(
                    active_key_pairs=len(key_pairs),
                    overdue_key_rotations=len(overdue),
                    active_pats=len(pats),
                    expiring_pats=len(expiring),
                    password_users=len(passwords),
                    password_users_without_mfa=len([e for e in passwords if not e.has_mfa]),
                    rotation_compliance_rate=(
                        round(compliant / rotatable * 100, 1) if rotatable else 100.0
                    ),
                )
            )
        except AppError as e:
            return Result.fail([f"Error building credential health summary: {e}"])

    def audit_password_and_mfa(self) -> Result[List[CredentialRosterEntryDTO]]:
        """Local-password identities, flagging those without MFA."""
        try:
            roster_result = self.get_roster()
            if not roster_result.success or roster_result.value is None:
                return Result.fail(roster_result.errors or ["Failed to build roster"])
            return Result.ok(
                [
                    e
                    for e in roster_result.value
                    if e.credential_type == CREDENTIAL_TYPE_PASSWORD
                ]
            )
        except AppError as e:
            return Result.fail([f"Error auditing passwords: {e}"])

    # ------------------------------------------------------------------
    # DUAL-KEY ROTATION
    # ------------------------------------------------------------------

    def get_rotation(self, user_name: str) -> Result[Optional[KeyRotationDTO]]:
        """The in-flight rotation for a user, if any."""
        try:
            return Result.ok(self.rotation_repo.find_active_by_user(user_name))
        except AppError as e:
            return Result.fail([f"Error retrieving key rotation: {e}"])

    def stage_secondary_key(
        self,
        user_name: str,
        public_key: str,
        client_application: Optional[str] = None,
        initiated_by: Optional[str] = None,
    ) -> Result[KeyRotationDTO]:
        """Step 1: set the new key as the secondary, leaving the primary live."""
        try:
            if not public_key:
                return Result.fail(["An RSA public key is required"])

            facts = self.gateway.describe_credentials(user_name)
            statements = self.gateway.render_stage_secondary_key(user_name, public_key)
            outcome = self.gateway.execute(statements)
            if not outcome.is_complete:
                return Result.fail(outcome.errors or ["Failed to stage secondary key"])

            existing = self.rotation_repo.find_active_by_user(user_name)
            refreshed = self.gateway.describe_credentials(user_name)
            rotation = KeyRotationDTO(
                rotation_id=existing.rotation_id if existing else str(uuid4()),
                user_name=user_name,
                stage=ROTATION_STAGE_STAGED,
                primary_fingerprint=(facts.rsa_public_key_fingerprint if facts else None),
                secondary_fingerprint=(
                    refreshed.rsa_public_key_2_fingerprint if refreshed else None
                ),
                staged_at=self._now(),
                initiated_by=initiated_by,
                client_application=client_application,
            )
            saved = self.rotation_repo.save(rotation)
            self.audit_logger.log_success(
                action="stage_secondary_key",
                target=user_name,
                details={"client_application": client_application},
            )
            return Result.ok(saved)
        except AppError as e:
            self.audit_logger.log_failure(
                action="stage_secondary_key", target=user_name, errors=[str(e)]
            )
            return Result.fail([f"Error staging secondary key: {e}"])

    def verify_secondary_key(self, user_name: str) -> Result[KeyRotationDTO]:
        """Step 2: confirm the client can authenticate with the staged key."""
        try:
            rotation = self.rotation_repo.find_active_by_user(user_name)
            if rotation is None:
                return Result.fail([f"No rotation in progress for '{user_name}'"])
            if rotation.stage == ROTATION_STAGE_NOT_STARTED:
                return Result.fail(["Stage a secondary key before verifying"])

            if not self.gateway.verify_secondary_key(user_name):
                return Result.fail(
                    [
                        "Secondary key is not usable yet - update the client credentials "
                        "and retry before promoting."
                    ]
                )

            saved = self.rotation_repo.save(
                replace(rotation, stage=ROTATION_STAGE_VERIFIED, verified_at=self._now())
            )
            self.audit_logger.log_success(action="verify_secondary_key", target=user_name)
            return Result.ok(saved)
        except AppError as e:
            return Result.fail([f"Error verifying secondary key: {e}"])

    def complete_rotation(self, user_name: str) -> Result[KeyRotationDTO]:
        """Step 3: promote the secondary key and clear the original primary."""
        try:
            rotation = self.rotation_repo.find_active_by_user(user_name)
            if rotation is None:
                return Result.fail([f"No rotation in progress for '{user_name}'"])
            if rotation.stage != ROTATION_STAGE_VERIFIED:
                return Result.fail(
                    ["Verify the secondary key before revoking the primary key"]
                )

            outcome = self.gateway.execute(
                self.gateway.render_promote_secondary_key(user_name)
            )
            if not outcome.is_complete:
                return Result.fail(outcome.errors or ["Failed to promote secondary key"])

            saved = self.rotation_repo.save(
                replace(
                    rotation,
                    stage=ROTATION_STAGE_COMPLETED,
                    completed_at=self._now(),
                    primary_fingerprint=rotation.secondary_fingerprint,
                    secondary_fingerprint=None,
                )
            )
            self.audit_logger.log_success(action="complete_key_rotation", target=user_name)
            return Result.ok(saved)
        except AppError as e:
            return Result.fail([f"Error completing key rotation: {e}"])

    def build_rotation_plan(self, user_name: str, public_key: str) -> Result[DdlPlanDTO]:
        """Dry run of the full rotation sequence for review or download."""
        try:
            statements = list(self.gateway.render_stage_secondary_key(user_name, public_key))
            statements.extend(self.gateway.render_promote_secondary_key(user_name))
            return Result.ok(DdlPlanDTO(statements=statements))
        except AppError as e:
            return Result.fail([f"Error building rotation plan: {e}"])

    # ------------------------------------------------------------------
    # ENFORCEMENT
    # ------------------------------------------------------------------

    def enforce_key_rotation_schedule(self) -> Result[Dict[str, Any]]:
        """Force a password change / flag every overdue key-pair owner."""
        try:
            roster_result = self.get_roster()
            if not roster_result.success or roster_result.value is None:
                return Result.fail(roster_result.errors or ["Failed to build roster"])

            overdue = [
                e
                for e in roster_result.value
                if e.credential_type == CREDENTIAL_TYPE_KEY_PAIR
                and e.rotation_status == ROTATION_STATUS_OVERDUE
            ]
            flagged: List[str] = []
            for entry in overdue:
                rotation = self.rotation_repo.find_active_by_user(entry.user_name)
                if rotation is None:
                    self.rotation_repo.save(
                        KeyRotationDTO(
                            rotation_id=str(uuid4()),
                            user_name=entry.user_name,
                            primary_fingerprint=entry.fingerprint,
                            notes="Flagged by the key rotation schedule enforcer",
                        )
                    )
                flagged.append(entry.user_name)

            self.audit_logger.log_success(
                action="enforce_key_rotation_schedule",
                target="ALL",
                details={"flagged": len(flagged)},
            )
            return Result.ok({"flagged_users": flagged, "count": len(flagged)})
        except AppError as e:
            return Result.fail([f"Error enforcing key rotation schedule: {e}"])

    def revoke_expired_pats(self) -> Result[Dict[str, Any]]:
        """Revoke every PAT that has passed its lifespan ceiling."""
        try:
            revoked: List[str] = []
            errors: List[str] = []
            for credential in self.credential_repo.find_by_type(CREDENTIAL_TYPE_PAT):
                if not self._is_pat_expired(credential):
                    continue
                outcome = self.gateway.execute(
                    self.gateway.render_revoke_pat(credential.user_name)
                )
                if outcome.is_complete:
                    self.credential_repo.save(replace(credential, status="REVOKED"))
                    revoked.append(credential.credential_id)
                else:
                    errors.extend(outcome.errors)

            self.audit_logger.log_success(
                action="revoke_expired_pats",
                target="ALL",
                details={"revoked": len(revoked)},
            )
            return Result.ok({"revoked": revoked, "errors": errors})
        except AppError as e:
            return Result.fail([f"Error revoking expired PATs: {e}"])

    def force_password_change(self, user_name: str) -> Result[ExecutionOutcomeDTO]:
        """Require the identity to set a new password at next login."""
        try:
            outcome = self.gateway.execute(
                self.gateway.render_force_password_change(user_name)
            )
            if not outcome.is_complete:
                return Result.fail(outcome.errors or ["Failed to force password change"])
            self.audit_logger.log_success(action="force_password_change", target=user_name)
            return Result.ok(outcome)
        except AppError as e:
            return Result.fail([f"Error forcing password change: {e}"])

    # ------------------------------------------------------------------
    # INTERNALS
    # ------------------------------------------------------------------

    def _entries_for(
        self, facts: NativeCredentialFactsDTO
    ) -> List[CredentialRosterEntryDTO]:
        """Roster rows for one identity's native credentials."""
        entries: List[CredentialRosterEntryDTO] = []

        if facts.has_rsa_public_key:
            age = self._age_days(facts.rsa_public_key_last_set_at)
            status = self._key_status(age)
            entries.append(
                CredentialRosterEntryDTO(
                    identifier=f"{facts.user_name}:RSA_PUBLIC_KEY",
                    user_name=facts.user_name,
                    user_type=facts.user_type,
                    credential_type=CREDENTIAL_TYPE_KEY_PAIR,
                    age_days=age,
                    lifespan_days=self.policy.key_pair_max_age_days,
                    rotation_status=status,
                    risk_severity=self._key_risk(status, facts.user_type),
                    fingerprint=facts.rsa_public_key_fingerprint,
                    has_mfa=facts.has_mfa,
                    has_secondary_key_staged=facts.has_rsa_public_key_2,
                    owner_email=facts.owner_email,
                )
            )

        if facts.has_pat:
            entries.append(
                CredentialRosterEntryDTO(
                    identifier=f"{facts.user_name}:PAT",
                    user_name=facts.user_name,
                    user_type=facts.user_type,
                    credential_type=CREDENTIAL_TYPE_PAT,
                    age_days=None,
                    lifespan_days=self.policy.pat_max_days_employee,
                    rotation_status=(
                        ROTATION_STATUS_DUE_SOON
                        if (facts.days_to_expiry or 999) <= self.policy.warn_within_days
                        else ROTATION_STATUS_CURRENT
                    ),
                    risk_severity=RISK_MEDIUM,
                    days_until_expiry=facts.days_to_expiry,
                    has_mfa=facts.has_mfa,
                    owner_email=facts.owner_email,
                )
            )

        if facts.has_password:
            age = self._age_days(facts.password_last_set_at)
            status = (
                ROTATION_STATUS_NO_MFA
                if not facts.has_mfa
                else self._password_status(age)
            )
            entries.append(
                CredentialRosterEntryDTO(
                    identifier=f"{facts.user_name}:PASSWORD",
                    user_name=facts.user_name,
                    user_type=facts.user_type,
                    credential_type=CREDENTIAL_TYPE_PASSWORD,
                    age_days=age,
                    lifespan_days=self.policy.password_max_age_days,
                    rotation_status=status,
                    risk_severity=(
                        RISK_CRITICAL
                        if not facts.has_mfa
                        else (
                            RISK_HIGH if status == ROTATION_STATUS_OVERDUE else RISK_LOW
                        )
                    ),
                    has_mfa=facts.has_mfa,
                    owner_email=facts.owner_email,
                )
            )
        return entries

    def _registered_pat_entries(self) -> List[CredentialRosterEntryDTO]:
        """Roster rows for PATs tracked in the control layer."""
        entries: List[CredentialRosterEntryDTO] = []
        try:
            credentials = self.credential_repo.find_by_type(CREDENTIAL_TYPE_PAT)
        except AppError as e:
            logger.warning("Could not read registered credentials: %s", e)
            return entries

        for credential in credentials:
            if credential.status != "ACTIVE":
                continue
            days = self._days_until(credential.expires_at)
            entries.append(
                CredentialRosterEntryDTO(
                    identifier=credential.credential_id,
                    user_name=credential.user_name,
                    user_type="PERSON",
                    credential_type=CREDENTIAL_TYPE_PAT,
                    age_days=self._age_days(credential.created_at),
                    lifespan_days=self.policy.pat_max_days_employee,
                    rotation_status=(
                        ROTATION_STATUS_OVERDUE
                        if days is not None and days < 0
                        else (
                            ROTATION_STATUS_DUE_SOON
                            if days is not None and days <= self.policy.warn_within_days
                            else ROTATION_STATUS_CURRENT
                        )
                    ),
                    risk_severity=(
                        RISK_HIGH if days is not None and days < 0 else RISK_MEDIUM
                    ),
                    fingerprint=credential.fingerprint,
                    expires_at=credential.expires_at,
                    days_until_expiry=days,
                )
            )
        return entries

    def _is_pat_expired(self, credential: UserCredentialDTO) -> bool:
        """Whether a tracked PAT is past its expiry or its lifespan ceiling."""
        if credential.status != "ACTIVE":
            return False
        days = self._days_until(credential.expires_at)
        if days is not None and days < 0:
            return True
        age = self._age_days(credential.created_at)
        return age is not None and age > self.policy.pat_max_days_employee

    def _key_status(self, age_days: Optional[int]) -> str:
        """Rotation status for a key of a given age."""
        if age_days is None:
            return ROTATION_STATUS_CURRENT
        if age_days > self.policy.key_pair_max_age_days:
            return ROTATION_STATUS_OVERDUE
        if age_days > self.policy.key_pair_max_age_days - self.policy.warn_within_days:
            return ROTATION_STATUS_DUE_SOON
        return ROTATION_STATUS_CURRENT

    def _password_status(self, age_days: Optional[int]) -> str:
        """Rotation status for a password of a given age."""
        if age_days is None:
            return ROTATION_STATUS_CURRENT
        if age_days > self.policy.password_max_age_days:
            return ROTATION_STATUS_OVERDUE
        return ROTATION_STATUS_CURRENT

    def _key_risk(self, status: str, user_type: str) -> str:
        """Risk weighting: stale service keys are the highest concern."""
        if status == ROTATION_STATUS_OVERDUE:
            return RISK_HIGH if user_type.upper() != "PERSON" else RISK_MEDIUM
        if status == ROTATION_STATUS_DUE_SOON:
            return RISK_MEDIUM
        return RISK_LOW

    @staticmethod
    def _risk_rank(severity: str) -> int:
        """Execute the risk rank operation."""
        order = (RISK_LOW, RISK_MEDIUM, RISK_HIGH, RISK_CRITICAL)
        return order.index(severity) if severity in order else 0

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
    def _age_days(cls, value: Optional[str]) -> Optional[int]:
        """Execute the age days operation."""
        parsed = cls._parse(value)
        if parsed is None:
            return None
        return (datetime.now(timezone.utc) - parsed).days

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
