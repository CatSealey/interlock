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
        """Initialize the component."""
        self.provider = provider

    # ------------------------------------------------------------------
    # EXECUTION
    # ------------------------------------------------------------------

    def execute(self, statements: Sequence[DdlStatementDTO]) -> ExecutionOutcomeDTO:
        """Execute the execute operation."""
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
        """Create or render render create user."""
        if request is None and archetype is None:
            return []
        return []

    def render_attribute_tags(
        self, user_name: str, tags: Mapping[str, str]
    ) -> List[DdlStatementDTO]:
        """Create or render render attribute tags."""
        if not user_name and not tags:
            return []
        return []

    def find_identity_collisions(
        self, user_name: str, email: str
    ) -> List[IdentityCollisionDTO]:
        """Return find identity collisions."""
        if not user_name and not email:
            return []
        return []

    # ------------------------------------------------------------------
    # LIFECYCLE
    # ------------------------------------------------------------------

    def list_owned_objects(self, user_name: str) -> List[OwnedObjectDTO]:
        """Return list owned objects."""
        if not user_name:
            return []
        return []

    def list_granted_roles(self, user_name: str) -> List[str]:
        """Return list granted roles."""
        if not user_name:
            return []
        return []

    def list_active_sessions(self, user_name: str) -> List[ActiveSessionDTO]:
        """Return list active sessions."""
        if not user_name:
            return []
        return []

    def render_soft_lock(self, user_name: str) -> List[DdlStatementDTO]:
        """Create or render render soft lock."""
        if not user_name:
            return []
        return []

    def render_abort_sessions(
        self, sessions: Sequence[ActiveSessionDTO]
    ) -> List[DdlStatementDTO]:
        """Create or render render abort sessions."""
        if not sessions:
            return []
        return []

    def render_revoke_roles(
        self, user_name: str, roles: Sequence[str]
    ) -> List[DdlStatementDTO]:
        """Create or render render revoke roles."""
        if not user_name and not roles:
            return []
        return []

    def render_transfer_ownership(
        self, objects: Sequence[OwnedObjectDTO]
    ) -> List[DdlStatementDTO]:
        """Create or render render transfer ownership."""
        if not objects:
            return []
        return []

    def render_drop_user(self, user_name: str) -> List[DdlStatementDTO]:
        """Create or render render drop user."""
        if not user_name:
            return []
        return []

    # ------------------------------------------------------------------
    # CREDENTIALS
    # ------------------------------------------------------------------

    def describe_credentials(self, user_name: str) -> Optional[NativeCredentialFactsDTO]:
        """Execute the describe credentials operation."""
        if not user_name:
            return None
        return None

    def describe_all_credentials(self) -> List[NativeCredentialFactsDTO]:
        """Execute the describe all credentials operation."""
        return []

    def render_stage_secondary_key(
        self, user_name: str, public_key: str
    ) -> List[DdlStatementDTO]:
        """Create or render render stage secondary key."""
        if not user_name and not public_key:
            return []
        return []

    def render_promote_secondary_key(self, user_name: str) -> List[DdlStatementDTO]:
        """Create or render render promote secondary key."""
        if not user_name:
            return []
        return []

    def render_revoke_secondary_key(self, user_name: str) -> List[DdlStatementDTO]:
        """Create or render render revoke secondary key."""
        if not user_name:
            return []
        return []

    def render_force_password_change(self, user_name: str) -> List[DdlStatementDTO]:
        """Create or render render force password change."""
        if not user_name:
            return []
        return []

    def render_revoke_pat(self, user_name: str) -> List[DdlStatementDTO]:
        """Create or render render revoke pat."""
        if not user_name:
            return []
        return []

    def verify_secondary_key(self, user_name: str) -> bool:
        """Execute the verify secondary key operation."""
        if not user_name:
            return False
        return False

    # ------------------------------------------------------------------
    # NETWORK
    # ------------------------------------------------------------------

    def render_network_policy(
        self, policy_name: str, allowed_cidrs: Sequence[str]
    ) -> List[DdlStatementDTO]:
        """Create or render render network policy."""
        if not policy_name and not allowed_cidrs:
            return []
        return []

    def render_bind_network_policy(
        self, user_name: str, policy_name: str
    ) -> List[DdlStatementDTO]:
        """Create or render render bind network policy."""
        if not user_name and not policy_name:
            return []
        return []

    def render_disable_user(self, user_name: str) -> List[DdlStatementDTO]:
        """Create or render render disable user."""
        if not user_name:
            return []
        return []

    def list_masked_roles(self) -> List[str]:
        """Return list masked roles."""
        return []

    # ------------------------------------------------------------------
    # SERVICE ACCOUNTS
    # ------------------------------------------------------------------

    def list_non_human_identities(self) -> List[NativeCredentialFactsDTO]:
        """Return list non human identities."""
        return []

    def list_interactive_logins(self, days: int = 30) -> List[InteractiveLoginDTO]:
        """Return list interactive logins."""
        if days <= 0:
            return []
        return []

    def get_credit_consumption(self, days: int = 30) -> Dict[str, float]:
        """Return get credit consumption."""
        if days <= 0:
            return {}
        return {}

    def render_convert_to_key_pair(
        self, user_name: str, public_key: str
    ) -> List[DdlStatementDTO]:
        """Create or render render convert to key pair."""
        if not user_name and not public_key:
            return []
        return []

    def render_block_browser_logins(
        self, user_name: str, policy_name: str
    ) -> List[DdlStatementDTO]:
        """Create or render render block browser logins."""
        if not user_name and not policy_name:
            return []
        return []

    def render_classify_as_service(self, user_name: str) -> List[DdlStatementDTO]:
        """Create or render render classify as service."""
        if not user_name:
            return []
        return []

    # ------------------------------------------------------------------
    # INTERNALS
    # ------------------------------------------------------------------

    def _message(self, action: str) -> str:
        """Execute the message operation."""
        return (
            f"The '{self.provider}' provider cannot {action} yet. "
            "Add a provider gateway under src/infrastructure/databases to enable it."
        )
