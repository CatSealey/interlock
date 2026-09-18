"""Column-level security domain models."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import datetime


class SensitivityLevel(Enum):
    """Sensitivity levels for columns."""
    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"
    CONFIDENTIAL = "CONFIDENTIAL"
    RESTRICTED = "RESTRICTED"


class ColumnPermissionType(Enum):
    """Types of column permissions."""
    ALLOW = "ALLOW"
    MASKED = "MASKED"
    DENY = "DENY"


class MaskingStrategy(Enum):
    """Masking strategies for sensitive columns."""
    PARTIAL_MASK = "PARTIAL_MASK"
    HASH = "HASH"
    REDACT = "REDACT"
    ENCRYPT = "ENCRYPT"


class WorkflowState(Enum):
    """Workflow states for CLS policies."""
    DRAFT = "DRAFT"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    ACTIVE = "ACTIVE"
    DEPRECATED = "DEPRECATED"
    DISABLED = "DISABLED"


# Type alias for column filters
ColumnFilter = Dict[str, Any]


@dataclass(frozen=True)
class CLSColumnDefinition:
    """Definition of a column under column-level security."""
    table_name: str
    column_name: str
    data_type: str
    sensitivity_level: str
    contains_pii: bool = False


@dataclass
class CLSMaskingRule:
    """Masking rule for a column under CLS policy."""
    rule_id: str
    column_id: str
    strategy: str
    parameters: Dict[str, Any]
    description: Optional[str] = None
    created_by: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def validate(self) -> List[str]:
        """Validate the masking rule.

        Returns:
            List of validation error messages. Empty list if valid.
        """
        errors = []

        if not self.rule_id:
            errors.append("rule_id is required")
        if not self.column_id:
            errors.append("column_id is required")
        if not self.strategy:
            errors.append("strategy is required")
        if self.parameters is None:
            errors.append("parameters is required")

        # PARTIAL_MASK requires specific parameters
        if self.strategy == MaskingStrategy.PARTIAL_MASK.value:
            if not self.parameters or not (
                "show_first" in self.parameters or "show_last" in self.parameters):
                errors.append(
                    "PARTIAL_MASK strategy requires 'show_first' or 'show_last' in parameters")

        return errors

    def to_dict(self) -> Dict[str, Any]:
        """Convert masking rule to dictionary.

        Returns:
            Dictionary representation of the masking rule.
        """
        return {
            "rule_id": self.rule_id,
            "column_id": self.column_id,
            "strategy": self.strategy,
            "parameters": self.parameters,
            "description": self.description,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


@dataclass
class CLSColumnPermission:
    """Column-level permission for a role or user."""
    permission_id: str
    column_id: str
    grantee_type: str
    grantee_name: str
    permission_type: str
    masking_rule_id: Optional[str] = None
    reason: Optional[str] = None
    granted_by: Optional[str] = None
    expires_at: Optional[datetime] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def validate(self) -> List[str]:
        """Validate the column permission.

        Returns:
            List of validation error messages. Empty list if valid.
        """
        errors = []

        if not self.permission_id:
            errors.append("permission_id is required")
        if not self.column_id:
            errors.append("column_id is required")
        if not self.grantee_type:
            errors.append("grantee_type is required")
        if not self.grantee_name:
            errors.append("grantee_name is required")
        if not self.permission_type:
            errors.append("permission_type is required")

        # MASKED permission requires masking_rule_id
        if self.permission_type == ColumnPermissionType.MASKED.value:
            if not self.masking_rule_id:
                errors.append("MASKED permission requires masking rule")

        return errors

    def to_dict(self) -> Dict[str, Any]:
        """Convert column permission to dictionary.

        Returns:
            Dictionary representation of the column permission.
        """
        return {
            "permission_id": self.permission_id,
            "column_id": self.column_id,
            "grantee_type": self.grantee_type,
            "grantee_name": self.grantee_name,
            "permission_type": self.permission_type,
            "masking_rule_id": self.masking_rule_id,
            "reason": self.reason,
            "expires_at": self.expires_at,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


@dataclass
class CLSPolicy:
    """Column-level security policy."""
    policy_id: str
    policy_name: str
    table_name: str
    database_name: str = ""
    schema_name: str = ""
    description: str = ""
    owner: Optional[str] = None
    owner_role_type: Optional[str] = None
    is_enabled: bool = True
    workflow_state: str = field(default_factory=lambda: WorkflowState.DRAFT.value)
    approved_by: Optional[str] = None
    approval_comment: Optional[str] = None
    columns: List[CLSColumnDefinition] = field(default_factory=list)
    masking_rules: List[CLSMaskingRule] = field(default_factory=list)
    permissions: List[CLSColumnPermission] = field(default_factory=list)
    created_by: str = ""
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def validate(self) -> List[str]:
        """Validate the CLS policy.

        Returns:
            List of validation error messages. Empty list if valid.
        """
        errors = []

        if not self.policy_id:
            errors.append("policy_id is required")
        if not self.policy_name:
            errors.append("policy_name is required")
        if not self.table_name:
            errors.append("table_name is required")

        # Validate all masking rules
        for rule in self.masking_rules:
            errors.extend(rule.validate())

        # Validate all permissions
        for perm in self.permissions:
            errors.extend(perm.validate())

        return errors

    def transition(self, target_state: str) -> None:
        """Execute the transition operation."""
        allowed = {
            WorkflowState.DRAFT.value: {WorkflowState.PENDING_APPROVAL.value},
            WorkflowState.PENDING_APPROVAL.value: {
                WorkflowState.APPROVED.value, WorkflowState.DISABLED.value},
            WorkflowState.APPROVED.value: {WorkflowState.ACTIVE.value},
            WorkflowState.ACTIVE.value: {WorkflowState.DEPRECATED.value},
            WorkflowState.DEPRECATED.value: {WorkflowState.DISABLED.value},
        }
        if target_state not in allowed.get(self.workflow_state, set()):
            raise ValueError(
                f"Cannot transition CLS policy from {self.workflow_state} to {target_state}")
        self.workflow_state = target_state

    def to_dict(self) -> Dict[str, Any]:
        """Convert CLS policy to dictionary.

        Returns:
            Dictionary representation of the policy.
        """
        return {
            "policy_id": self.policy_id,
            "policy_name": self.policy_name,
            "table_name": self.table_name,
            "database_name": self.database_name,
            "schema_name": self.schema_name,
            "description": self.description,
            "owner": self.owner,
            "owner_role_type": self.owner_role_type,
            "is_enabled": self.is_enabled,
            "workflow_state": self.workflow_state,
            "approved_by": self.approved_by,
            "approval_comment": self.approval_comment,
            "columns": [
                {
                    "table_name": col.table_name,
                    "column_name": col.column_name,
                    "data_type": col.data_type,
                    "sensitivity_level": col.sensitivity_level,
                    "contains_pii": col.contains_pii,
                }
                for col in self.columns
            ],
            "masking_rules": [rule.to_dict() for rule in self.masking_rules],
            "permissions": [perm.to_dict() for perm in self.permissions],
            "created_by": self.created_by,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CLSPolicy":
        """Create a CLS policy from a dictionary."""
        columns = [CLSColumnDefinition(**column) for column in data.get("columns", [])]
        rules = [CLSMaskingRule(**rule) for rule in data.get("masking_rules", [])]
        permissions = [
            CLSColumnPermission(**permission) for permission in data.get("permissions", [])]
        return cls(
            policy_id=data["policy_id"],
            policy_name=data["policy_name"],
            table_name=data["table_name"],
            database_name=data.get("database_name", ""),
            schema_name=data.get("schema_name", ""),
            description=data.get("description", ""),
            owner=data.get("owner"),
            owner_role_type=data.get("owner_role_type"),
            is_enabled=data.get("is_enabled", True),
            workflow_state=data.get("workflow_state", WorkflowState.DRAFT.value),
            approved_by=data.get("approved_by"),
            approval_comment=data.get("approval_comment"),
            columns=columns,
            masking_rules=rules,
            permissions=permissions,
            created_by=data.get("created_by", ""),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )
