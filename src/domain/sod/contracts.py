"""SoD-specific contracts and interfaces"""

from typing import Any, Protocol, List, Optional
from dataclasses import dataclass


@dataclass(frozen=True)
class SoDConstraintDTO:
    """DTO for SoD constraint"""
    constraint_name: str
    constraint_type: str
    role_or_function_a: str
    role_or_function_b: str
    description: Optional[str] = None
    severity: str = "HIGH"
    is_enabled: bool = True
    enforced_on: Optional[str] = None


@dataclass(frozen=True)
class SoDViolationDTO:
    """DTO for SoD violation"""
    violation_id: str
    constraint_name: str
    user_or_role: str
    violation_type: str
    role_a: str
    role_b: str
    severity: str
    is_resolved: bool = False
    resolution_notes: Optional[str] = None


@dataclass(frozen=True)
class SoDScanResultDTO:
    """Outcome of a toxic-combination scan."""
    constraints_scanned: int
    users_evaluated: int
    new_violations: List[SoDViolationDTO]
    already_open: int = 0
    hierarchy_available: bool = True
    warnings: Optional[List[str]] = None


class SoDConstraintRepository(Protocol):
    """Repository for SoD constraints"""

    def save(self, entity: SoDConstraintDTO) -> SoDConstraintDTO:
        """Save or update constraint"""
        ...

    def find_all(self) -> List[SoDConstraintDTO]:
        """Get all constraints"""
        ...

    def find_by_id(self, entity_id: str) -> Optional[SoDConstraintDTO]:
        """Get constraint by name"""
        ...

    def find_by_severity(self, severity: str) -> List[SoDConstraintDTO]:
        """Get constraints by severity level"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete constraint by name"""
        ...


class SoDViolationRepository(Protocol):
    """Repository for SoD violations"""

    def save(self, entity: SoDViolationDTO) -> SoDViolationDTO:
        """Save or update violation"""
        ...

    def find_all(self) -> List[SoDViolationDTO]:
        """Get all violations"""
        ...

    def find_by_constraint(self, constraint_name: str) -> List[SoDViolationDTO]:
        """Get violations for a constraint"""
        ...

    def find_unresolved(self) -> List[SoDViolationDTO]:
        """Get unresolved violations"""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete violation by ID"""
        ...


class SoDValidator(Protocol):
    """Validator for SoD constraints and violations"""

    def validate_constraint(self, constraint: Any) -> List[str]:
        """Validate constraint definition - accepts domain models or DTOs"""
        ...

    def validate_violation(self, violation: Any) -> List[str]:
        """Validate violation - accepts domain models or DTOs"""
        ...
