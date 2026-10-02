"""SoD (Separation of Duties) Domain Models"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
from enum import Enum


class ConstraintType(Enum):
    """SoD constraint type"""
    MUTUAL_EXCLUSION = "MUTUAL_EXCLUSION"  # Two roles cannot be held together
    TEMPORAL = "TEMPORAL"  # Roles cannot be used in sequence
    FUNCTIONAL = "FUNCTIONAL"  # Functions cannot be performed together


@dataclass
class SoDConstraintDefinition:
    """SoD Constraint model with embedded business rules"""
    constraint_name: str
    constraint_type: str  # MUTUAL_EXCLUSION, TEMPORAL, or FUNCTIONAL
    role_or_function_a: str
    role_or_function_b: str
    description: Optional[str] = None
    severity: str = "HIGH"  # LOW, MEDIUM, HIGH, CRITICAL
    is_enabled: bool = True
    enforced_on: Optional[str] = None  # Database, Schema, or Table
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> List[str]:
        """Validate constraint against business rules"""
        errors = []

        # Constraint name required
        if not self.constraint_name:
            errors.append("Constraint name is required")

        # Type validation
        if self.constraint_type not in [e.value for e in ConstraintType]:
            errors.append(
                f"Invalid constraint type. Must be {', '.join([e.value for e in ConstraintType])}"
            )

        # Role/function A required
        if not self.role_or_function_a:
            errors.append("Role or function A is required")

        # Role/function B required
        if not self.role_or_function_b:
            errors.append("Role or function B is required")

        # Cannot have same role/function
        if self.role_or_function_a == self.role_or_function_b:
            errors.append("Cannot have the same role/function for both A and B")

        # Severity validation
        if self.severity not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
            errors.append("Severity must be LOW, MEDIUM, HIGH, or CRITICAL")

        return errors

    # ============================================================================
    # SERIALIZATION
    # ============================================================================

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary"""
        return {
            'constraint_name': self.constraint_name,
            'constraint_type': self.constraint_type,
            'role_or_function_a': self.role_or_function_a,
            'role_or_function_b': self.role_or_function_b,
            'description': self.description,
            'severity': self.severity,
            'is_enabled': self.is_enabled,
            'enforced_on': self.enforced_on,
            'created_at': self.created_at.isoformat(),
            'created_by': self.created_by,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SoDConstraintDefinition':
        """Deserialize from dictionary"""
        if isinstance(data.get('created_at'), str):
            created_at = datetime.fromisoformat(data['created_at'])
        else:
            created_at = data.get('created_at', datetime.now(timezone.utc))

        return cls(
            constraint_name=data['constraint_name'],
            constraint_type=data['constraint_type'],
            role_or_function_a=data['role_or_function_a'],
            role_or_function_b=data['role_or_function_b'],
            description=data.get('description'),
            severity=data.get('severity', 'HIGH'),
            is_enabled=data.get('is_enabled', True),
            enforced_on=data.get('enforced_on'),
            created_at=created_at,
            created_by=data.get('created_by'),
        )


@dataclass
class SoDViolation:
    """SoD Violation - when a user/role holds conflicting roles"""
    violation_id: str
    constraint_name: str
    user_or_role: str
    violation_type: str  # USER or ROLE
    role_a: str
    role_b: str
    severity: str
    detected_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    is_resolved: bool = False
    resolution_notes: Optional[str] = None

    # ============================================================================
    # VALIDATION
    # ============================================================================

    def validate(self) -> List[str]:
        """Validate violation"""
        errors = []

        if not self.constraint_name:
            errors.append("Constraint name is required")

        if not self.user_or_role:
            errors.append("User or role name is required")

        if self.violation_type not in ["USER", "ROLE"]:
            errors.append("Violation type must be USER or ROLE")

        if not self.role_a or not self.role_b:
            errors.append("Both conflicting roles are required")

        return errors

    # ============================================================================
    # SERIALIZATION
    # ============================================================================

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary"""
        return {
            'violation_id': self.violation_id,
            'constraint_name': self.constraint_name,
            'user_or_role': self.user_or_role,
            'violation_type': self.violation_type,
            'role_a': self.role_a,
            'role_b': self.role_b,
            'severity': self.severity,
            'detected_at': self.detected_at.isoformat(),
            'is_resolved': self.is_resolved,
            'resolution_notes': self.resolution_notes,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SoDViolation':
        """Deserialize from dictionary"""
        if isinstance(data.get('detected_at'), str):
            detected_at = datetime.fromisoformat(data['detected_at'])
        else:
            detected_at = data.get('detected_at', datetime.now(timezone.utc))

        return cls(
            violation_id=data['violation_id'],
            constraint_name=data['constraint_name'],
            user_or_role=data['user_or_role'],
            violation_type=data['violation_type'],
            role_a=data['role_a'],
            role_b=data['role_b'],
            severity=data['severity'],
            detected_at=detected_at,
            is_resolved=data.get('is_resolved', False),
            resolution_notes=data.get('resolution_notes'),
        )
