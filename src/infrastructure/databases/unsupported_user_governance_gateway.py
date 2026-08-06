"""Fallback user-governance gateway for providers without an implementation yet.

Reads return empty results and writes report a clear, actionable error rather
than raising, so a provider gains the tabs in read-only form instead of failing
the whole page.
"""

from __future__ import annotations

from typing import Dict, List, Mapping, Optional, Sequence

from src.domain.user.governance_contracts import (
    ActiveSessionDTO,
    DdlStatementDTO,
    ExecutionOutcomeDTO,
    IdentityCollisionDTO,
    InteractiveLoginDTO,
    NativeCredentialFactsDTO,
    OwnedObjectDTO,
    ProvisioningArchetypeDTO,
    ProvisioningRequestDTO,
)


class UnsupportedUserGovernanceGateway:
    """Satisfies every user-governance gateway protocol without executing DDL."""

    def __init__(self, provider: str) -> None:
        self.provider = provider

    # ------------------------------------------------------------------
    # EXECUTION
    # ------------------------------------------------------------------

    def execute(self, statements: Sequence[DdlStatementDTO]) -> ExecutionOutcomeDTO:
        return ExecutionOutcomeDTO(
            failed=[s.statement for s in statements],
            errors=[self._message("execute user-governance statements")],
        )

    # ------------------------------------------------------------------
    # PROVISIONING
    # ------------------------------------------------------------------

    def render_create_user(
        self, request: ProvisioningRequestDTO, archetype: ProvisioningArchetypeDTO
    ) -> List[DdlStatementDTO]:
        return []

    def render_attribute_tags(
        self, user_name: str, tags: Mapping[str, str]
    ) -> List[DdlStatementDTO]:
        return []

    def find_identity_collisions(
        self, user_name: str, email: str
    ) -> List[IdentityCollisionDTO]:
        return []

    # ------------------------------------------------------------------
    # LIFECYCLE
    # ------------------------------------------------------------------

    def list_owned_objects(self, user_name: str) -> List[OwnedObjectDTO]:
        return []

    def list_granted_roles(self, user_name: str) -> List[str]:
        return []

    def list_active_sessions(self, user_name: str) -> List[ActiveSessionDTO]:
        return []

    def render_soft_lock(self, user_name: str) -> List[DdlStatementDTO]:
        return []

    def render_abort_sessions(
        self, sessions: Sequence[ActiveSessionDTO]
    ) -> List[DdlStatementDTO]:
        return []

    def render_revoke_roles(
        self, user_name: str, roles: Sequence[str]
    ) -> List[DdlStatementDTO]:
        return []

    def render_transfer_ownership(
        self, objects: Sequence[OwnedObjectDTO]
    ) -> List[DdlStatementDTO]:
        return []

    def render_drop_user(self, user_name: str) -> List[DdlStatementDTO]:
        return []

    # ------------------------------------------------------------------
    # CREDENTIALS
    # ------------------------------------------------------------------

    def describe_credentials(self, user_name: str) -> Optional[NativeCredentialFactsDTO]:
        return None

    def describe_all_credentials(self) -> List[NativeCredentialFactsDTO]:
        return []

    def render_stage_secondary_key(
        self, user_name: str, public_key: str
    ) -> List[DdlStatementDTO]:
        return []

    def render_promote_secondary_key(self, user_name: str) -> List[DdlStatementDTO]:
        return []

    def render_revoke_secondary_key(self, user_name: str) -> List[DdlStatementDTO]:
        return []

    def render_force_password_change(self, user_name: str) -> List[DdlStatementDTO]:
        return []

    def render_revoke_pat(self, user_name: str) -> List[DdlStatementDTO]:
        return []

    def verify_secondary_key(self, user_name: str) -> bool:
        return False

    # ------------------------------------------------------------------
    # NETWORK
    # ------------------------------------------------------------------

    def render_network_policy(
        self, policy_name: str, allowed_cidrs: Sequence[str]
    ) -> List[DdlStatementDTO]:
        return []

    def render_bind_network_policy(
        self, user_name: str, policy_name: str
    ) -> List[DdlStatementDTO]:
        return []

    def render_disable_user(self, user_name: str) -> List[DdlStatementDTO]:
        return []

    def list_masked_roles(self) -> List[str]:
        return []

    # ------------------------------------------------------------------
    # SERVICE ACCOUNTS
    # ------------------------------------------------------------------

    def list_non_human_identities(self) -> List[NativeCredentialFactsDTO]:
        return []

    def list_interactive_logins(self, days: int = 30) -> List[InteractiveLoginDTO]:
        return []

    def get_credit_consumption(self, days: int = 30) -> Dict[str, float]:
        return {}

    def render_convert_to_key_pair(
        self, user_name: str, public_key: str
    ) -> List[DdlStatementDTO]:
        return []

    def render_block_browser_logins(
        self, user_name: str, policy_name: str
    ) -> List[DdlStatementDTO]:
        return []

    def render_classify_as_service(self, user_name: str) -> List[DdlStatementDTO]:
        return []

    # ------------------------------------------------------------------
    # INTERNALS
    # ------------------------------------------------------------------

    def _message(self, action: str) -> str:
        return (
            f"The '{self.provider}' provider cannot {action} yet. "
            "Add a provider gateway under src/infrastructure/databases to enable it."
        )
