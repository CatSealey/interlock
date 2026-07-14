"""Migration Validators - Business rule validation"""

from typing import Any, Dict, List
from src.domain.migration.models import MigrationPlan, MigrationPhase, AssessmentResult


class MigrationValidator:
    """Validates migration plans and related entities"""

    @staticmethod
    def validate_plan(plan: MigrationPlan) -> List[str]:
        """Validate entire migration plan"""
        errors = []

        # Use model's own validation
        errors.extend(plan.validate())

        # Additional business rule validation
        if not plan.phases:
            errors.append("Migration plan must have at least one phase")

        if plan.status.value not in ["PENDING", "ASSESSMENT", "PLANNING", "EXECUTING", "VALIDATING", "COMPLETED", "FAILED", "ROLLED_BACK"]:
            errors.append("Invalid migration status")

        if plan.approval_status not in ["PENDING", "APPROVED", "REJECTED"]:
            errors.append("Invalid approval status")

        return errors

    @staticmethod
    def validate_phase_sequence(phases: List[MigrationPhase]) -> List[str]:
        """Validate phase sequencing"""
        errors = []

        if not phases:
            return errors

        # Check for consecutive numbering
        sorted_phases = sorted(phases, key=lambda p: p.phase_number)
        for i, phase in enumerate(sorted_phases, start=1):
            if phase.phase_number != i:
                errors.append(f"Phase numbers must be consecutive. Expected {i}, got {phase.phase_number}")

        # Check for unique phase IDs
        phase_ids = [p.phase_id for p in phases]
        if len(phase_ids) != len(set(phase_ids)):
            errors.append("Duplicate phase IDs detected")

        return errors

    @staticmethod
    def validate_assessment(assessment: AssessmentResult) -> List[str]:
        """Validate assessment result"""
        errors = []

        errors.extend(assessment.validate())

        if not assessment.assessment_types:
            errors.append("Assessment must have at least one assessment type")

        if assessment.total_account_roles < 0:
            errors.append("Total account roles cannot be negative")

        if assessment.total_findings < 0:
            errors.append("Total findings cannot be negative")

        if assessment.total_findings != len(assessment.findings):
            errors.append("Total findings count does not match findings list length")

        return errors

    @staticmethod
    def check_naming_convention(role_name: str) -> bool:
        """Check if role name follows naming convention (PREFIX__TYPE)"""
        if not role_name or "__" not in role_name:
            return False
        parts = role_name.split("__")
        return len(parts) >= 2 and all(part.strip() for part in parts)

    @staticmethod
    def detect_cycles(roles_mapping: Dict[str, Any]) -> List[str]:
        """Detect cyclic dependencies in role hierarchy"""
        errors = []
        visited = set()
        rec_stack = set()

        def has_cycle(role, visited, rec_stack) -> bool:
            visited.add(role)
            rec_stack.add(role)

            if role in roles_mapping:
                for neighbor in roles_mapping[role]:
                    if neighbor not in visited:
                        if has_cycle(neighbor, visited, rec_stack):
                            return True
                    elif neighbor in rec_stack:
                        return True

            rec_stack.remove(role)
            return False

        for role in roles_mapping:
            if role not in visited:
                if has_cycle(role, visited, rec_stack):
                    errors.append(f"Cyclic dependency detected involving {role}")

        return errors

    @staticmethod
    def validate_privilege_conflicts(user_roles: Dict[str, Any]) -> List[str]:
        """Detect privilege conflicts in user role assignments"""
        errors = []

        for user, roles in user_roles.items():
            # Check for conflicting roles (e.g., ANALYST + DATA_ENGINEER both have SELECT)
            if len(roles) > 1:
                # Simplified conflict detection - can be extended with real privilege mapping
                role_types = [r.split("__")[1] if "__" in r else r for r in roles]
                if "ANALYST" in role_types and "ENGINEER" in role_types:
                    errors.append(f"User {user} has potentially conflicting roles: {roles}")

        return errors
