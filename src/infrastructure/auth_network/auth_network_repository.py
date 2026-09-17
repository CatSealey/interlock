"""Auth/Network Security Repository - Policy persistence via Snowflake"""

import logging
from typing import Any, Dict, List, Optional, Union
from src.domain.auth_network.contracts import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceRuleDTO,
    IPWhitelistEntryDTO,
    IPWhitelistRepository,
    AuthNetworkSecurityRepository,
)
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol

logger = logging.getLogger(__name__)


class PolicyRepositoryImpl(
    GenericJsonRepository[Union[NetworkPolicyDTO, AuthenticationPolicyDTO]],
    AuthNetworkSecurityRepository):
    """Repository for storing and retrieving security policies using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        # Use a central table for auth/network policies
        """Initialize the component."""
        super().__init__(client, "AUTH_NETWORK_POLICIES")

    def _to_dict(self, entity: Union[NetworkPolicyDTO, AuthenticationPolicyDTO]) -> Dict[str, Any]:
        """Convert policy to dict for storage"""
        if isinstance(entity, NetworkPolicyDTO):
            return {
                'type': 'network',
                'policy_id': entity.policy_id,
                'policy_name': entity.policy_name,
                'policy_type': entity.policy_type,
                'description': entity.description,
                'is_enabled': entity.is_enabled,
                'ip_whitelist_entries': entity.ip_whitelist_entries or [],
                'vpc_rules': entity.vpc_rules or [],
                'created_by': entity.created_by,
                'scope': entity.scope,
                'bound_entities': entity.bound_entities or [],
                'blocked_ip_list': entity.blocked_ip_list or [],
                'expiration_date': entity.expiration_date,
            }
        return {
            'type': 'authentication',
            'policy_id': entity.policy_id,
            'policy_name': entity.policy_name,
            'description': entity.description,
            'requires_mfa': entity.requires_mfa,
            'requires_sso': entity.requires_sso,
            'ip_restricted': entity.ip_restricted,
            'allowed_auth_methods': entity.allowed_auth_methods or [],
            'created_by': entity.created_by,
            'is_enabled': entity.is_enabled,
            'enforcement_mode': entity.enforcement_mode,
            'client_types_allowed': entity.client_types_allowed or [],
            'attached_user_count': entity.attached_user_count,
        }

    def _from_dict(self, data: Dict[str, Any]) -> Union[NetworkPolicyDTO, AuthenticationPolicyDTO]:
        """Convert dict to policy DTO"""
        policy_type = data.get('type', 'network')
        if policy_type == 'network':
            return NetworkPolicyDTO(
                policy_id=str(data.get('policy_id', '')),
                policy_name=str(data.get('policy_name', '')),
                policy_type=str(data.get('policy_type', '')),
                description=data.get('description'),
                is_enabled=bool(data.get('is_enabled', True)),
                ip_whitelist_entries=data.get('ip_whitelist_entries', []),
                vpc_rules=data.get('vpc_rules', []),
                created_by=data.get('created_by'),
                scope=str(data.get('scope', 'ACCOUNT')),
                bound_entities=data.get('bound_entities', []),
                blocked_ip_list=data.get('blocked_ip_list', []),
                expiration_date=data.get('expiration_date'),
            )
        return AuthenticationPolicyDTO(
            policy_id=str(data.get('policy_id', '')),
            policy_name=str(data.get('policy_name', '')),
            description=data.get('description'),
            requires_mfa=data.get('requires_mfa', False),
            requires_sso=data.get('requires_sso', False),
            ip_restricted=data.get('ip_restricted', False),
            allowed_auth_methods=data.get('allowed_auth_methods', []),
            created_by=data.get('created_by'),
            is_enabled=data.get('is_enabled', True),
            enforcement_mode=str(data.get('enforcement_mode', 'STRICT')),
            client_types_allowed=data.get('client_types_allowed', []),
            attached_user_count=int(data.get('attached_user_count', 0)),
        )

    def _get_id(self, entity: Union[NetworkPolicyDTO, AuthenticationPolicyDTO]) -> str:
        """Extract ID from policy"""
        return entity.policy_id

    # ============================================================================
    # AuthNetworkSecurityRepository Implementation
    # ============================================================================

    def find_all_network_policies(self) -> List[NetworkPolicyDTO]:
        """Retrieve all network policies"""
        all_policies = self.find_all()
        return [p for p in all_policies if isinstance(p, NetworkPolicyDTO)]

    def find_network_policy_by_id(self, policy_id: str) -> Optional[NetworkPolicyDTO]:
        """Retrieve network policy by ID"""
        policy = self.find_by_id(policy_id)
        if isinstance(policy, NetworkPolicyDTO):
            return policy
        return None

    def find_all_authentication_policies(self) -> List[AuthenticationPolicyDTO]:
        """Retrieve all authentication policies"""
        all_policies = self.find_all()
        return [p for p in all_policies if isinstance(p, AuthenticationPolicyDTO)]

    def find_authentication_policy_by_id(self, policy_id: str) -> Optional[AuthenticationPolicyDTO]:
        """Retrieve authentication policy by ID"""
        policy = self.find_by_id(policy_id)
        if isinstance(policy, AuthenticationPolicyDTO):
            return policy
        return None

    def find_compliance_rules(self, framework: str) -> List[ComplianceRuleDTO]:
        """Retrieve compliance rules for framework (Stubbed for now)"""
        return []



class IPWhitelistRepositoryImpl(GenericJsonRepository[IPWhitelistEntryDTO], IPWhitelistRepository):
    """Repository for storing and retrieving IP whitelist entries using Snowflake"""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "IP_WHITELIST_ENTRIES")

    def _to_dict(self, entity: IPWhitelistEntryDTO) -> Dict[str, Any]:
        """Convert entry to dict"""
        return {
            'entry_id': entity.entry_id,
            'ip_address': entity.ip_address,
            'cidr_notation': entity.cidr_notation,
            'description': entity.description,
            'department': entity.department,
            'approved_by': entity.approved_by,
            'is_active': entity.is_active,
        }

    def _from_dict(self, data: Dict[str, Any]) -> IPWhitelistEntryDTO:
        """Convert dict to entry"""
        return IPWhitelistEntryDTO(
            entry_id=data.get('entry_id', ''),
            ip_address=data.get('ip_address', ''),
            cidr_notation=data.get('cidr_notation'),
            description=data.get('description'),
            department=data.get('department'),
            approved_by=data.get('approved_by'),
            is_active=data.get('is_active', True),
        )

    def _get_id(self, entity: IPWhitelistEntryDTO) -> str:
        """Extract ID from entry"""
        return entity.entry_id

    def find_by_ip(self, ip_address: str) -> Optional[IPWhitelistEntryDTO]:
        """Retrieve entry by IP address"""
        all_entries = self.find_all()
        for entry in all_entries:
            if entry.ip_address == ip_address:
                return entry
        return None
