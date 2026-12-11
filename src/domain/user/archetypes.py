"""Provisioning archetypes: the baseline identity templates.

A registry rather than a conditional chain, so a new archetype is an addition
here and needs no change to the provisioning service (open/closed).
"""

from __future__ import annotations

from typing import Dict, List, Optional

from src.domain.user.governance_contracts import (
    IDENTITY_TYPE_BREAK_GLASS,
    IDENTITY_TYPE_HUMAN_SSO,
    IDENTITY_TYPE_SERVICE_PRINCIPAL,
    ProvisioningArchetypeDTO,
)

HUMAN_SSO = ProvisioningArchetypeDTO(
    identity_type=IDENTITY_TYPE_HUMAN_SSO,
    label="Human User (SSO)",
    description=(
        "Disables local password, binds corporate SAML SSO, assigns a default "
        "compute warehouse and attaches the HUMAN_STANDARD authentication policy."
    ),
    user_type="PERSON",
    auth_policy="HUMAN_STANDARD",
    requires_sso=True,
    requires_mfa=True,
    requires_local_password=False,
    requires_key_pair=False,
    requires_owner_email=False,
    blocks_browser_login=False,
    default_secondary_roles="ALL",
    requires_dual_approval=False,
)

SERVICE_PRINCIPAL = ProvisioningArchetypeDTO(
    identity_type=IDENTITY_TYPE_SERVICE_PRINCIPAL,
    label="Service Principal (Non-Human)",
    description=(
        "Requires an application owner and business justification, forces "
        "key-pair or PAT authentication and blocks interactive browser logins."
    ),
    user_type="SERVICE",
    auth_policy="SERVICE_PRINCIPAL",
    requires_sso=False,
    requires_mfa=False,
    requires_local_password=False,
    requires_key_pair=True,
    requires_owner_email=True,
    blocks_browser_login=True,
    default_secondary_roles="NONE",
    requires_dual_approval=False,
)

BREAK_GLASS_ADMIN = ProvisioningArchetypeDTO(
    identity_type=IDENTITY_TYPE_BREAK_GLASS,
    label="Break-Glass Emergency Admin",
    description=(
        "Forces a local password with hardware MFA and a short password "
        "expiry, and attaches the HUMAN_ADMIN authentication policy."
    ),
    user_type="PERSON",
    auth_policy="HUMAN_ADMIN",
    requires_sso=False,
    requires_mfa=True,
    requires_local_password=True,
    requires_key_pair=False,
    requires_owner_email=False,
    blocks_browser_login=False,
    default_secondary_roles="NONE",
    requires_dual_approval=True,
    password_max_age_days=7,
)


class ArchetypeRegistry:
    """Lookup for the supported provisioning archetypes."""

    def __init__(self, archetypes: Optional[List[ProvisioningArchetypeDTO]] = None) -> None:
        """Initialize the component."""
        defaults = [HUMAN_SSO, SERVICE_PRINCIPAL, BREAK_GLASS_ADMIN]
        self._by_type: Dict[str, ProvisioningArchetypeDTO] = {
            a.identity_type: a for a in (archetypes or defaults)
        }

    def all(self) -> List[ProvisioningArchetypeDTO]:
        """Every registered archetype, in registration order."""
        return list(self._by_type.values())

    def get(self, identity_type: str) -> Optional[ProvisioningArchetypeDTO]:
        """The archetype for an identity type, or None if unknown."""
        return self._by_type.get((identity_type or "").upper())

    def require(self, identity_type: str) -> ProvisioningArchetypeDTO:
        """The archetype for an identity type, raising if unknown."""
        archetype = self.get(identity_type)
        if archetype is None:
            raise ValueError(f"Unknown identity type: {identity_type}")
        return archetype
