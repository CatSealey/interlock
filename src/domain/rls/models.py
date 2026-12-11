"""RLS (Row-Level Security) Domain Models"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
from enum import Enum


class PolicyType(Enum):
    """RLS policy type"""
    MASKING = "MASKING"
    ROW_ACCESS = "ROW_ACCESS"


@dataclass
class RLSPolicyDefinition:
    """RLS Policy model with embedded business rules"""
    policy_name: str
    table_name: str
    policy_type: str  # MASKING or ROW_ACCESS
    expression: str
    database_name: Optional[str] = None
    schema_name: Optional[str] = None
    columns_affected: Optional[List[str]] = None
    description: Optional[str] = None
    is_enabled: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> List[str]:
        """Validate policy against business rules"""
        errors = []

        # Policy name required
        if not self.policy_name:
            errors.append("Policy name is required")

        # Policy type validation
        if self.policy_type not in [e.value for e in PolicyType]:
            errors.append(
                f"Invalid policy type. Must be {', '.join([e.value for e in PolicyType])}")

        # Expression required and non-empty
        if not self.expression or not self.expression.strip():
            errors.append("Policy expression is required")

        # Table name required
        if not self.table_name:
            errors.append("Table name is required")

        # Schema required for row access policies
        if self.policy_type == PolicyType.ROW_ACCESS.value and not self.schema_name:
            errors.append("Schema name required for row access policies")

        return errors

    # ============================================================================
    # SERIALIZATION
    # ============================================================================

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary"""
        return {
            'policy_name': self.policy_name,
            'table_name': self.table_name,
            'policy_type': self.policy_type,
            'expression': self.expression,
            'database_name': self.database_name,
            'schema_name': self.schema_name,
            'columns_affected': self.columns_affected,
            'description': self.description,
            'is_enabled': self.is_enabled,
            'created_at': self.created_at.isoformat(),
            'created_by': self.created_by,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RLSPolicyDefinition':
        """Deserialize from dictionary"""
        if isinstance(data.get('created_at'), str):
            created_at = datetime.fromisoformat(data['created_at'])
        else:
            created_at = data.get('created_at', datetime.now(timezone.utc))

        return cls(
            policy_name=data['policy_name'],
            table_name=data['table_name'],
            policy_type=data['policy_type'],
            expression=data['expression'],
            database_name=data.get('database_name'),
            schema_name=data.get('schema_name'),
            columns_affected=data.get('columns_affected'),
            description=data.get('description'),
            is_enabled=data.get('is_enabled', True),
            created_at=created_at,
            created_by=data.get('created_by'),
        )


@dataclass
class RLSPolicyAssignment:
    """Assignment of RLS policy to a user/role"""
    assignment_id: str
    policy_name: str
    grantee_type: str  # USER or ROLE
    grantee_name: str
    assignment_reason: Optional[str] = None
    is_exception: bool = False
    approved_by: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> List[str]:
        """Validate assignment"""
        errors = []

        if not self.policy_name:
            errors.append("Policy name is required")

        if self.grantee_type not in ["USER", "ROLE"]:
            errors.append("Grantee type must be USER or ROLE")

        if not self.grantee_name:
            errors.append("Grantee name is required")

        # Exception policies require approval
        if self.is_exception and not self.approved_by:
            errors.append("Exception assignments require approval")

        return errors

    # ============================================================================
    # SERIALIZATION
    # ============================================================================

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary"""
        return {
            'assignment_id': self.assignment_id,
            'policy_name': self.policy_name,
            'grantee_type': self.grantee_type,
            'grantee_name': self.grantee_name,
            'assignment_reason': self.assignment_reason,
            'is_exception': self.is_exception,
            'approved_by': self.approved_by,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RLSPolicyAssignment':
        """Deserialize from dictionary"""
        if isinstance(data.get('created_at'), str):
            created_at = datetime.fromisoformat(data['created_at'])
        else:
            created_at = data.get('created_at', datetime.now(timezone.utc))

        return cls(
            assignment_id=data['assignment_id'],
            policy_name=data['policy_name'],
            grantee_type=data['grantee_type'],
            grantee_name=data['grantee_name'],
            assignment_reason=data.get('assignment_reason'),
            is_exception=data.get('is_exception', False),
            approved_by=data.get('approved_by'),
            created_at=created_at,
            is_active=data.get('is_active', True),
        )
