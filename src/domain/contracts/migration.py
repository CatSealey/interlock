"""Migration contracts"""

from typing import Protocol, List, Optional
from dataclasses import dataclass


@dataclass(frozen=True)
class MigrationPlanDTO:
    """DTO for migration plan"""
    plan_id: str
    plan_name: str
    source_system: str
    target_system: str
    status: str
    description: Optional[str] = None
    approval_status: str = "PENDING"
    business_owner: Optional[str] = None


@dataclass(frozen=True)
class AssessmentDTO:
    """DTO for assessment"""
    assessment_id: str
    plan_id: str
    assessment_type: str
    findings: int
    status: str


@dataclass(frozen=True)
class MigrationPhaseDTO:
    """DTO for migration phase"""
    phase_id: str
    plan_id: str
    phase_number: int
    description: str
    duration_days: int
    risk_level: str
    status: str


@dataclass(frozen=True)
class ValidationResultDTO:
    """DTO for validation result"""
    validation_id: str
    plan_id: str
    check_type: str
    passed: bool
    error_count: int = 0


class MigrationRepository(Protocol):
    """Repository for migration"""
    def save(self, item) -> any: ...
    def find_all(self) -> List: ...
    def find_by_id(self, id: str) -> Optional[any]: ...
    def delete(self, id: str) -> bool: ...


class MigrationValidator(Protocol):
    """Validator for migration"""
    def validate_plan(self, plan) -> List[str]: ...
    def validate_assessment(self, assessment) -> List[str]: ...
    def check_naming_convention(self, name: str) -> bool: ...
