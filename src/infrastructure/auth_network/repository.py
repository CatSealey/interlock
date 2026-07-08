"""Auth/Network Security Repository - Policy persistence"""

from typing import Any, Dict, List, Optional
from src.domain.contracts.auth_network import (
    AuthNetworkSecurityRepository,
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
    ComplianceRuleDTO,
    IPWhitelistEntryDTO,
    IPWhitelistRepository,
)
from src.infrastructure.persistence.base_repository import BaseRepository, StateStore


class PolicyRepositoryImpl(BaseRepository[NetworkPolicyDTO], AuthNetworkSecurityRepository):
    """Repository for storing and retrieving security policies"""

    def __init__(self, state_store: StateStore) -> None:
        super().__init__(state_store, "AUTH_NETWORK_POLICIES")
        self._network_policies_key = "NETWORK_POLICIES"
        self._auth_policies_key = "AUTHENTICATION_POLICIES"
        self._compliance_rules_key = "COMPLIANCE_RULES"

    def _to_dict(self, entity: NetworkPolicyDTO) -> Dict[str, Any]:
        """Convert policy to dict"""
        return {
            'policy_id': entity.policy_id,
            'policy_name': entity.policy_name,
            'policy_type': entity.policy_type,
            'description': entity.description,
            'is_enabled': entity.is_enabled,
            'ip_whitelist_entries': entity.ip_whitelist_entries or [],
            'vpc_rules': entity.vpc_rules or [],
            'created_by': entity.created_by,
        }

    def _from_dict(self, data: Dict[str, Any]) -> NetworkPolicyDTO:
        """Convert dict to policy"""
        return NetworkPolicyDTO(
            policy_id=str(data.get('policy_id', '')),
            policy_name=str(data.get('policy_name', '')),
            policy_type=str(data.get('policy_type', '')),
            description=data.get('description'),
            is_enabled=bool(data.get('is_enabled', True)),
            ip_whitelist_entries=data.get('ip_whitelist_entries', []),
            vpc_rules=data.get('vpc_rules', []),
            created_by=data.get('created_by'),
        )

    def _get_id(self, entity: NetworkPolicyDTO) -> str:
        """Extract ID from policy"""
        return entity.policy_id

    # ============================================================================
    # NETWORK POLICY OPERATIONS
    # ============================================================================

    def save_network_policy(self, policy: NetworkPolicyDTO) -> NetworkPolicyDTO:
        """Save network security policy"""
        policies = self.state_store.get(self._network_policies_key, {})
        policies[policy.policy_id] = self._to_dict(policy)
        self.state_store.set(self._network_policies_key, policies)
        return policy

    def find_all_network_policies(self) -> List[NetworkPolicyDTO]:
        """Retrieve all network policies"""
        policies = self.state_store.get(self._network_policies_key, {})
        return [self._from_dict(data) for data in policies.values()]

    def find_network_policy(self, policy_id: str) -> Optional[NetworkPolicyDTO]:
        """Find network policy by ID"""
        policies = self.state_store.get(self._network_policies_key, {})
        data = policies.get(policy_id)
        return self._from_dict(data) if data else None

    def find_network_policy_by_id(self, policy_id: str) -> Optional[NetworkPolicyDTO]:
        """Alias for find_network_policy for protocol compliance"""
        return self.find_network_policy(policy_id)

    def delete_network_policy(self, policy_id: str) -> bool:
        """Delete network policy"""
        policies = self.state_store.get(self._network_policies_key, {})
        if policy_id in policies:
            del policies[policy_id]
            self.state_store.set(self._network_policies_key, policies)
            return True
        return False

    # ============================================================================
    # AUTHENTICATION POLICY OPERATIONS
    # ============================================================================

    def save_auth_policy(self, policy: AuthenticationPolicyDTO) -> AuthenticationPolicyDTO:
        """Save authentication policy"""
        policies = self.state_store.get(self._auth_policies_key, {})
        policies[policy.policy_id] = {
            'policy_id': policy.policy_id,
            'policy_name': policy.policy_name,
            'description': policy.description,
            'requires_mfa': policy.requires_mfa,
            'requires_sso': policy.requires_sso,
            'ip_restricted': policy.ip_restricted,
            'allowed_auth_methods': policy.allowed_auth_methods or [],
            'created_by': policy.created_by,
            'is_enabled': policy.is_enabled,
        }
        self.state_store.set(self._auth_policies_key, policies)
        return policy

    def find_all_auth_policies(self) -> List[AuthenticationPolicyDTO]:
        """Retrieve all authentication policies"""
        policies = self.state_store.get(self._auth_policies_key, {})
        result = []
        for data in policies.values():
            result.append(AuthenticationPolicyDTO(
                policy_id=data.get('policy_id'),
                policy_name=data.get('policy_name'),
                description=data.get('description'),
                requires_mfa=data.get('requires_mfa', False),
                requires_sso=data.get('requires_sso', False),
                ip_restricted=data.get('ip_restricted', False),
                allowed_auth_methods=data.get('allowed_auth_methods', []),
                created_by=data.get('created_by'),
                is_enabled=data.get('is_enabled', True),
            ))
        return result

    def find_auth_policy(self, policy_id: str) -> Optional[AuthenticationPolicyDTO]:
        """Find authentication policy by ID"""
        policies = self.state_store.get(self._auth_policies_key, {})
        data = policies.get(policy_id)
        if not data:
            return None
        return AuthenticationPolicyDTO(
            policy_id=data.get('policy_id'),
            policy_name=data.get('policy_name'),
            description=data.get('description'),
            requires_mfa=data.get('requires_mfa', False),
            requires_sso=data.get('requires_sso', False),
            ip_restricted=data.get('ip_restricted', False),
            allowed_auth_methods=data.get('allowed_auth_methods', []),
            created_by=data.get('created_by'),
            is_enabled=data.get('is_enabled', True),
        )

    def find_all_authentication_policies(self) -> List[AuthenticationPolicyDTO]:
        """Alias for find_all_auth_policies for protocol compliance"""
        return self.find_all_auth_policies()

    def find_authentication_policy_by_id(self, policy_id: str) -> Optional[AuthenticationPolicyDTO]:
        """Alias for find_auth_policy for protocol compliance"""
        return self.find_auth_policy(policy_id)

    def delete_auth_policy(self, policy_id: str) -> bool:
        """Delete authentication policy"""
        policies = self.state_store.get(self._auth_policies_key, {})
        if policy_id in policies:
            del policies[policy_id]
            self.state_store.set(self._auth_policies_key, policies)
            return True
        return False

    # ============================================================================
    # COMPLIANCE RULE OPERATIONS
    # ============================================================================

    def find_compliance_rules(self, framework: str) -> List[ComplianceRuleDTO]:
        """Retrieve compliance rules for framework"""
        rules = self.state_store.get(self._compliance_rules_key, {})
        result = []
        for data in rules.values():
            if data.get('framework') == framework:
                result.append(ComplianceRuleDTO(
                    rule_id=data.get('rule_id'),
                    rule_name=data.get('rule_name'),
                    framework=data.get('framework'),
                    description=data.get('description'),
                    validation_criteria=data.get('validation_criteria'),
                    remediation_steps=data.get('remediation_steps'),
                    severity=data.get('severity', 'MEDIUM'),
                    is_mandatory=data.get('is_mandatory', True),
                ))
        return result

    # ============================================================================
    # PROTOCOL METHODS (for AuthNetworkSecurityRepository)
    # ============================================================================

    def save(self, policy: 'NetworkPolicyDTO') -> 'NetworkPolicyDTO':
        """Generic save method"""
        if isinstance(policy, NetworkPolicyDTO):
            return self.save_network_policy(policy)
        elif isinstance(policy, AuthenticationPolicyDTO):
            return self.save_auth_policy(policy)
        raise ValueError(f"Unsupported policy type: {type(policy)}")

    def find_all(self) -> List[NetworkPolicyDTO]:
        """Generic find all method"""
        return self.find_all_network_policies()

    def find_by_id(self, policy_id: str) -> Optional[NetworkPolicyDTO]:
        """Generic find by ID method"""
        policy = self.find_network_policy(policy_id)
        if policy:
            return policy
        return self.find_auth_policy(policy_id)

    def delete(self, policy_id: str) -> bool:
        """Generic delete method"""
        if self.delete_network_policy(policy_id):
            return True
        return self.delete_auth_policy(policy_id)


class IPWhitelistRepositoryImpl(BaseRepository[IPWhitelistEntryDTO], IPWhitelistRepository):
    """Repository for storing and retrieving IP whitelist entries"""

    def __init__(self, state_store: StateStore) -> None:
        super().__init__(state_store, "IP_WHITELIST_ENTRIES")
        self._entries_key = "IP_WHITELIST"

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
            entry_id=str(data.get('entry_id', '')),
            ip_address=str(data.get('ip_address', '')),
            cidr_notation=data.get('cidr_notation'),
            description=data.get('description'),
            department=data.get('department'),
            approved_by=data.get('approved_by'),
            is_active=bool(data.get('is_active', True)),
        )

    def _get_id(self, entity: IPWhitelistEntryDTO) -> str:
        """Extract ID from entry"""
        return entity.entry_id

    # ============================================================================
    # IP WHITELIST OPERATIONS
    # ============================================================================

    def save(self, entry: IPWhitelistEntryDTO) -> IPWhitelistEntryDTO:
        """Save IP whitelist entry"""
        entries = self.state_store.get(self._entries_key, {})
        entries[entry.entry_id] = self._to_dict(entry)
        self.state_store.set(self._entries_key, entries)
        return entry

    def find_all(self) -> List[IPWhitelistEntryDTO]:
        """Retrieve all IP whitelist entries"""
        entries = self.state_store.get(self._entries_key, {})
        return [self._from_dict(data) for data in entries.values()]

    def find_by_id(self, entry_id: str) -> Optional[IPWhitelistEntryDTO]:
        """Find entry by ID"""
        entries = self.state_store.get(self._entries_key, {})
        data = entries.get(entry_id)
        return self._from_dict(data) if data else None

    def find_by_ip(self, ip_address: str) -> Optional[IPWhitelistEntryDTO]:
        """Find entry by IP address"""
        entries = self.state_store.get(self._entries_key, {})
        for data in entries.values():
            if data.get('ip_address') == ip_address:
                return self._from_dict(data)
        return None

    def delete(self, entry_id: str) -> bool:
        """Delete entry by ID"""
        entries = self.state_store.get(self._entries_key, {})
        if entry_id in entries:
            del entries[entry_id]
            self.state_store.set(self._entries_key, entries)
            return True
        return False
