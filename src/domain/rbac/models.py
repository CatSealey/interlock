"""RBAC Domain Models - Core business logic encapsulated in entities"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


# ============================================================================
# ENUMERATIONS
# ============================================================================

class RoleScope(str, Enum):
    """Valid role scopes in Snowflake"""
    ACCOUNT = "ACCOUNT"
    DATABASE = "DATABASE"
    SCHEMA = "SCHEMA"


class RoleType(str, Enum):
    """Role type classification"""
    MANAGED = "MANAGED"
    BESPOKE = "BESPOKE"
    SYSTEM = "SYSTEM"


# ============================================================================
# CONSTANTS
# ============================================================================

PROTECTED_ROLES = {
    "ACCOUNTADMIN",
    "SECURITYADMIN",
    "USERADMIN",
    "SYSADMIN",
    "PUBLIC",
    "ORGADMIN"
}


# ============================================================================
# DOMAIN MODELS
# ============================================================================

@dataclass(frozen=True)
class RoleDefinition:
    """
    Core RBAC domain model - represents a role definition.

    Encapsulates:
    - Role metadata
    - Business rules (validation, hierarchy)
    - Domain-specific behavior

    No dependencies on frameworks or external systems.
    """
    role_name: str
    role_scope: RoleScope
    access_level: Optional[str] = None
    database_name: Optional[str] = None
    schema_name: Optional[str] = None
    parent_role_name: Optional[str] = None
    is_bespoke: bool = False
    is_enabled: bool = True
    business_owner: Optional[str] = None
    review_frequency_days: int = 90
    business_justification: Optional[str] = None

    # ============================================================================
    # BUSINESS RULES (encapsulated as methods)
    # ============================================================================

    def is_protected(self) -> bool:
        """Check if this role is system-protected and cannot be modified"""
        return self.role_name in PROTECTED_ROLES

    def can_be_modified(self) -> bool:
        """Check if this role can be modified"""
        return not self.is_protected() and self.is_enabled

    def can_have_parent(self) -> bool:
        """Check if this role type can have a parent"""
        return not self.is_protected()

    def is_account_scope(self) -> bool:
        """Check if account-level scope"""
        return self.role_scope == RoleScope.ACCOUNT

    def is_database_scope(self) -> bool:
        """Check if database-level scope"""
        return self.role_scope == RoleScope.DATABASE

    def is_schema_scope(self) -> bool:
        """Check if schema-level scope"""
        return self.role_scope == RoleScope.SCHEMA

    # ============================================================================
    # VALIDATION (business rule enforcement)
    # ============================================================================

    def validate(self) -> List[str]:
        """
        Validate role definition against business rules.
        Returns list of errors (empty if valid).
        """
        errors = []

        # Rule 1: Cannot modify protected roles
        if self.is_protected():
            errors.append(f"Role '{self.role_name}' is system-protected and cannot be created")

        # Rule 2: Naming convention validation
        if not self._validate_naming():
            errors.append(
                f"Role name '{self.role_name}' does not follow naming "
                f"convention (must contain '__')")

        # Rule 3: Database scope requires database name
        if self.is_database_scope() and not self.database_name:
            errors.append("Database scope requires database name")

        # Rule 4: Schema scope requires database and schema names
        if self.is_schema_scope():
            if not self.database_name:
                errors.append("Schema scope requires database name")
            if not self.schema_name:
                errors.append("Schema scope requires schema name")

        # Rule 5: Parent role validation
        if self.parent_role_name:
            if not self.can_have_parent():
                errors.append(f"Role '{self.role_name}' cannot have a parent role")
            if self.parent_role_name in PROTECTED_ROLES:
                errors.append(f"Cannot set protected role '{self.parent_role_name}' as parent")

        # Rule 6: Bespoke role requirements
        if self.is_bespoke and not self.business_owner:
            errors.append("Bespoke roles require a business owner")
        if self.is_bespoke and not self.business_justification:
            errors.append("Bespoke roles require a business justification")
        if self.is_bespoke and self.review_frequency_days not in {30, 90, 365}:
            errors.append("Bespoke role review frequency must be 30, 90, or 365 days")

        return errors

    def _validate_naming(self) -> bool:
        """Internal validation: check naming convention"""
        return "__" in self.role_name and all(
            part.isupper() or part.isdigit()
            for part in self.role_name.split("__")
        )

    # ============================================================================
    # SERIALIZATION
    # ============================================================================

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for persistence"""
        return {
            'ROLE_NAME': self.role_name,
            'ROLE_SCOPE': self.role_scope.value,
            'ACCESS_LEVEL': self.access_level,
            'DATABASE_NAME': self.database_name,
            'SCHEMA_NAME': self.schema_name,
            'PARENT_ROLE_NAME': self.parent_role_name,
            'IS_BESPOKE': self.is_bespoke,
            'IS_ENABLED': self.is_enabled,
            'BUSINESS_OWNER': self.business_owner,
            'REVIEW_FREQUENCY_DAYS': self.review_frequency_days,
            'BUSINESS_JUSTIFICATION': self.business_justification,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RoleDefinition':
        """Create from dictionary"""
        return cls(
            role_name=data['ROLE_NAME'],
            role_scope=RoleScope(data['ROLE_SCOPE']),
            access_level=data.get('ACCESS_LEVEL'),
            database_name=data.get('DATABASE_NAME'),
            schema_name=data.get('SCHEMA_NAME'),
            parent_role_name=data.get('PARENT_ROLE_NAME'),
            is_bespoke=data.get('IS_BESPOKE', False),
            is_enabled=data.get('IS_ENABLED', True),
            business_owner=data.get('BUSINESS_OWNER'),
            review_frequency_days=data.get('REVIEW_FREQUENCY_DAYS', 90),
            business_justification=data.get('BUSINESS_JUSTIFICATION'),
        )


@dataclass(frozen=True)
class RoleBinding:
    """
    Domain model for assigning roles to users/roles.

    Represents a grant of a role to a grantee.
    """
    role_name: str
    grantee_type: str  # 'USER' or 'ROLE'
    grantee_name: str
    binding_reason: Optional[str] = None
    is_exception: bool = False
    approved_by: Optional[str] = None
    expires_at: Optional[str] = None

    def is_user_binding(self) -> bool:
        """Check if binding is for a user"""
        return self.grantee_type == "USER"

    def is_role_binding(self) -> bool:
        """Check if binding is for a role"""
        return self.grantee_type == "ROLE"

    def is_expired(self) -> bool:
        """Check if binding has expired"""
        if not self.expires_at:
            return False
        try:
            expiry = datetime.fromisoformat(self.expires_at)
            return datetime.now() > expiry
        except ValueError:
            return False

    # ============================================================================
    # SERIALIZATION
    # ============================================================================

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'ROLE_NAME': self.role_name,
            'GRANTEE_TYPE': self.grantee_type,
            'GRANTEE_NAME': self.grantee_name,
            'BINDING_REASON': self.binding_reason,
            'IS_EXCEPTION': self.is_exception,
            'APPROVED_BY': self.approved_by,
            'EXPIRES_AT': self.expires_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RoleBinding':
        """Create from dictionary"""
        return cls(
            role_name=data['ROLE_NAME'],
            grantee_type=data['GRANTEE_TYPE'],
            grantee_name=data['GRANTEE_NAME'],
            binding_reason=data.get('BINDING_REASON'),
            is_exception=data.get('IS_EXCEPTION', False),
            approved_by=data.get('APPROVED_BY'),
            expires_at=data.get('EXPIRES_AT'),
        )
