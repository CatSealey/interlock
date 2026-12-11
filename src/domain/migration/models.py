"""Migration Domain Models - Core business logic for migration workflows"""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum


class MigrationStatus(str, Enum):
    """Migration status"""
    PENDING = "PENDING"
    ASSESSMENT = "ASSESSMENT"
    PLANNING = "PLANNING"
    EXECUTING = "EXECUTING"
    VALIDATING = "VALIDATING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"


class PhaseStatus(str, Enum):
    """Phase execution status"""
    NOT_STARTED = "NOT_STARTED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"


class AssessmentType(str, Enum):
    """Assessment scope type"""
    ACCOUNT_ROLES = "ACCOUNT_ROLES"
    DATABASE_ROLES = "DATABASE_ROLES"
    SCHEMA_ROLES = "SCHEMA_ROLES"
    USER_ASSIGNMENTS = "USER_ASSIGNMENTS"
    ROLE_ASSIGNMENTS = "ROLE_ASSIGNMENTS"
    PRIVILEGES = "PRIVILEGES"
    RLS_POLICIES = "RLS_POLICIES"
    MASKING_POLICIES = "MASKING_POLICIES"
    NETWORK_POLICIES = "NETWORK_POLICIES"
    AUTH_POLICIES = "AUTH_POLICIES"
    WAREHOUSES = "WAREHOUSES"
    RESOURCE_MONITORS = "RESOURCE_MONITORS"


class ValidationCheckType(str, Enum):
    """Types of validation checks"""
    CYCLE_DETECTION = "CYCLE_DETECTION"
    PARENT_VALIDATION = "PARENT_VALIDATION"
    ORPHAN_DETECTION = "ORPHAN_DETECTION"
    PRIVILEGE_CONFLICT = "PRIVILEGE_CONFLICT"
    NAMING_CONFLICT = "NAMING_CONFLICT"
    PERMISSIONS_MATCH = "PERMISSIONS_MATCH"
    SOD_COMPLIANCE = "SOD_COMPLIANCE"
    ACCESS_STABILITY = "ACCESS_STABILITY"


@dataclass
class AssessmentFinding:
    """A single finding from assessment"""
    finding_id: str
    assessment_type: AssessmentType
    severity: str  # INFO, WARNING, ERROR
    title: str
    description: str
    affected_items: list[str] = field(default_factory=list)
    remediation: str | None = None
    found_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass
class AssessmentResult:
    """Complete assessment result from environment scan"""
    assessment_id: str
    migration_plan_id: str
    assessment_types: list[AssessmentType] = field(default_factory=list)
    total_account_roles: int = 0
    total_database_roles: int = 0
    total_user_assignments: int = 0
    total_findings: int = 0
    findings: list[AssessmentFinding] = field(default_factory=list)
    assessment_date: datetime = field(default_factory=lambda: datetime.now(UTC))
    status: str = "COMPLETED"

    def validate(self) -> list[str]:
        """Validate assessment result"""
        errors = []
        if not self.assessment_id:
            errors.append("Assessment ID is required")
        if not self.migration_plan_id:
            errors.append("Migration plan ID is required")
        return errors

    def get_findings_by_severity(self, severity: str) -> list[AssessmentFinding]:
        """Get findings filtered by severity"""
        return [f for f in self.findings if f.severity == severity]


@dataclass
class LegacyRoleMapping:
    """Mapping between legacy and InterLock roles"""
    legacy_role_name: str
    interlock_role_name: str
    interlock_type: str
    parent_role: str | None = None
    naming_conflict: bool = False
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def validate(self) -> list[str]:
        """Validate role mapping"""
        errors = []
        if not self.legacy_role_name:
            errors.append("Legacy role name is required")
        if not self.interlock_role_name:
            errors.append("InterLock role name is required")
        return errors


@dataclass
class NormalizationResult:
    """Result of import and normalization process"""
    import_id: str
    migration_plan_id: str
    total_roles: int = 0
    successfully_mapped: int = 0
    conflicts_resolved: int = 0
    mappings: list[LegacyRoleMapping] = field(default_factory=list)
    validation_errors: list[str] = field(default_factory=list)
    import_date: datetime = field(default_factory=lambda: datetime.now(UTC))
    status: str = "COMPLETED"

    def validate(self) -> list[str]:
        """Validate normalization result"""
        errors = []
        if not self.import_id:
            errors.append("Import ID is required")
        if self.successfully_mapped > self.total_roles:
            errors.append("Successfully mapped cannot exceed total roles")
        return errors


@dataclass
class MigrationPhase:
    """Single phase in a migration plan"""
    phase_id: str
    plan_id: str
    phase_number: int
    description: str
    duration_days: int
    risk_level: str  # LOW, MEDIUM, HIGH
    is_reversible: bool = True
    affected_user_count: int = 0
    status: PhaseStatus = PhaseStatus.NOT_STARTED
    start_date: datetime | None = None
    end_date: datetime | None = None
    rollback_point: str | None = None
    notes: str | None = None

    def validate(self) -> list[str]:
        """Validate phase definition"""
        errors = []
        if not self.phase_id:
            errors.append("Phase ID is required")
        if self.phase_number < 1:
            errors.append("Phase number must be >= 1")
        if self.duration_days < 1:
            errors.append("Duration must be at least 1 day")
        if self.risk_level not in ["LOW", "MEDIUM", "HIGH"]:
            errors.append("Invalid risk level")
        return errors


@dataclass
class DryRunResult:
    """Results from dry-run simulation"""
    dry_run_id: str
    migration_plan_id: str
    roles_to_create: int = 0
    roles_to_modify: int = 0
    roles_to_delete: int = 0
    user_reassignments: int = 0
    privilege_changes: int = 0
    policies_to_apply: int = 0
    conflicts_identified: int = 0
    estimated_downtime_minutes: int = 0
    affected_applications: list[str] = field(default_factory=list)
    estimated_rollback_minutes: int = 30
    simulation_date: datetime = field(default_factory=lambda: datetime.now(UTC))
    status: str = "COMPLETED"

    def validate(self) -> list[str]:
        """Validate dry-run result"""
        errors = []
        if not self.dry_run_id:
            errors.append("Dry run ID is required")
        if self.estimated_downtime_minutes < 0:
            errors.append("Estimated downtime cannot be negative")
        return errors


@dataclass
class ValidationResult:
    """Result of post-migration validation"""
    validation_id: str
    migration_plan_id: str
    check_type: ValidationCheckType
    passed: bool
    before_value: str | None = None
    after_value: str | None = None
    affected_users: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    validated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def validate(self) -> list[str]:
        """Validate validation result"""
        errors = []
        if not self.validation_id:
            errors.append("Validation ID is required")
        if not self.migration_plan_id:
            errors.append("Migration plan ID is required")
        return errors


@dataclass
class MigrationPlan:
    """
    Core migration plan entity - orchestrates entire migration workflow.

    Encapsulates:
    - Plan metadata and status tracking
    - Phase definitions and sequencing
    - Business rules and constraints
    - Domain-specific behavior
    """
    plan_id: str
    plan_name: str
    source_system: str
    target_system: str
    status: MigrationStatus = MigrationStatus.PENDING
    description: str | None = None
    phases: list[MigrationPhase] = field(default_factory=list)
    assessment_result: AssessmentResult | None = None
    normalization_result: NormalizationResult | None = None
    dry_run_result: DryRunResult | None = None
    validation_results: list[ValidationResult] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    created_by: str | None = None
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_by: str | None = None
    business_owner: str | None = None
    approval_status: str = "PENDING"  # PENDING, APPROVED, REJECTED

    # =========================================================================
    # BUSINESS RULES
    # =========================================================================

    def validate(self) -> list[str]:
        """Validate migration plan"""
        errors = []

        # Required fields
        if not self.plan_id:
            errors.append("Plan ID is required")
        if not self.plan_name:
            errors.append("Plan name is required")
        if not self.source_system:
            errors.append("Source system is required")
        if not self.target_system:
            errors.append("Target system is required")

        # Phase validation
        if self.phases:
            phase_numbers = [p.phase_number for p in self.phases]
            if len(phase_numbers) != len(set(phase_numbers)):
                errors.append("Duplicate phase numbers detected")
            for phase in self.phases:
                errors.extend(phase.validate())

        return errors

    def can_execute_phase(self, phase_number: int) -> bool:
        """Check if a phase can be executed"""
        if self.status == MigrationStatus.FAILED or self.status == MigrationStatus.ROLLED_BACK:
            return False

        # Find phase
        phase = self.get_phase_by_number(phase_number)
        if not phase:
            return False

        # Check if all previous phases are completed
        for p in self.phases:
            if p.phase_number < phase_number:
                if p.status != PhaseStatus.COMPLETED:
                    return False

        return True

    def get_phase_by_number(self, phase_number: int) -> MigrationPhase | None:
        """Get phase by number"""
        for phase in self.phases:
            if phase.phase_number == phase_number:
                return phase
        return None

    def is_approval_required(self) -> bool:
        """Check if approval is required before execution"""
        return self.approval_status == "PENDING"

    def can_rollback(self) -> bool:
        """Check if rollback is available"""
        # Can rollback if any phase has a rollback point
        return any(p.rollback_point for p in self.phases)

    def get_rollback_phases(self) -> list[MigrationPhase]:
        """Get all phases with rollback points"""
        return [p for p in self.phases if p.rollback_point]

    def completion_percentage(self) -> int:
        """Calculate migration completion percentage"""
        if not self.phases:
            return 0
        completed = sum(1 for p in self.phases if p.status == PhaseStatus.COMPLETED)
        return int((completed / len(self.phases)) * 100)
