"""RBAC Template Models - Pre-built role structures for common scenarios"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum


class TemplateType(str, Enum):
    """Supported RBAC template types"""
    DATA_PLATFORM = "data_platform_basic"
    ANALYTICS = "analytics"
    ENGINEERING = "engineering"
    FINANCE_SEGREGATED = "finance_segregated"
    FINANCE = "finance"
    HEALTHCARE_COMPLIANT = "healthcare_compliant"
    MANUFACTURING_OPS = "manufacturing_ops"
    GOVERNMENT_FED = "government_fed"
    CUSTOM = "custom_blank"


@dataclass
class TemplateRole:
    """Role definition within a template"""
    name: str
    suffix: str
    scope: str  # ACCOUNT, DATABASE, SCHEMA
    description: str
    database_name: Optional[str] = None
    schema_name: Optional[str] = None
    business_owner: Optional[str] = None
    is_bespoke: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage"""
        return {
            "name": self.name,
            "suffix": self.suffix,
            "scope": self.scope,
            "description": self.description,
            "database_name": self.database_name,
            "schema_name": self.schema_name,
            "business_owner": self.business_owner,
            "is_bespoke": self.is_bespoke,
        }


@dataclass
class TemplateGrant:
    """Grant relationship within a template (parent → child)"""
    parent_role_name: str
    child_role_name: str
    description: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage"""
        return {
            "parent_role_name": self.parent_role_name,
            "child_role_name": self.child_role_name,
            "description": self.description,
        }


@dataclass
class RBACTemplate:
    """Complete RBAC template with roles and hierarchy"""
    template_type: TemplateType
    name: str
    description: str
    documentation: str
    roles: List[TemplateRole]
    grants: List[TemplateGrant]
    use_cases: List[str]  # When to use this template
    created_at: str = ""
    version: str = "1.0"

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage/export"""
        return {
            "template_type": self.template_type.value,
            "name": self.name,
            "description": self.description,
            "documentation": self.documentation,
            "roles": [r.to_dict() for r in self.roles],
            "grants": [g.to_dict() for g in self.grants],
            "use_cases": self.use_cases,
            "created_at": self.created_at,
            "version": self.version,
        }

    @property
    def role_count(self) -> int:
        """Total number of roles in this template"""
        return len(self.roles)

    @property
    def grant_count(self) -> int:
        """Total number of grants in this template"""
        return len(self.grants)

    def validate(self) -> List[str]:
        """Validate template integrity"""
        errors = []

        # Verify all grant references exist
        role_names = {r.name.upper() for r in self.roles}
        # Whitelist standard Snowflake roles that are commonly used as parents
        system_roles = {
            "SYSADMIN", "SECURITYADMIN", "ACCOUNTADMIN", "USERADMIN", "ORGADMIN", "PUBLIC"}

        for grant in self.grants:
            p_name = grant.parent_role_name.upper()
            c_name = grant.child_role_name.upper()

            if p_name not in role_names and p_name not in system_roles:
                errors.append(f"Grant parent not found: {grant.parent_role_name}")
            if c_name not in role_names:
                errors.append(f"Grant child not found: {grant.child_role_name}")

        # Check for circular dependencies (simple check)
        for grant in self.grants:
            for other_grant in self.grants:
                if (grant.parent_role_name == other_grant.child_role_name and
                    grant.child_role_name == other_grant.parent_role_name):
                    errors.append(
                        f"Circular dependency detected: {grant.parent_role_name}"
                        f"↔ {grant.child_role_name}")

        # Verify no duplicate roles
        if len(role_names) != len(self.roles):
            errors.append("Duplicate role names found in template")

        return errors
