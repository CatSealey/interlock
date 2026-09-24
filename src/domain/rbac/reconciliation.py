"""Reconciliation Service - Detect drift between control layer and Snowflake"""

from typing import Any, List, Dict, Optional
from dataclasses import dataclass
from src.domain.rbac.contracts import RoleHierarchyDiscoveryGateway, RoleRepository
from src.domain.core.exceptions import AppError


@dataclass
class DriftResult:
    """Result of reconciliation check"""
    missing_roles: List[str]  # Defined in control layer but not in Snowflake
    rogue_roles: List[str]    # In Snowflake but not in control layer
    aligned_roles: List[str]  # In sync
    total_control: int
    total_actual: int
    compliance_score: float   # Percentage (0-100)


class ReconciliationService:
    """Service for detecting drift between control layer and Snowflake"""

    # Snowflake built-in system roles - exclude from reconciliation
    SYSTEM_ROLES = {
        "ACCOUNTADMIN",
        "SECURITYADMIN",
        "USERADMIN",
        "SYSADMIN",
        "PUBLIC",
        "ORGADMIN",
        "SNOWFLAKE_LEARNING_ROLE",
    }

    def __init__(
        self,
        role_repository: RoleRepository,
        executor: Optional[RoleHierarchyDiscoveryGateway] = None,
    ):
        """Initialize the component."""
        self.role_repo = role_repository
        self.executor = executor

    def check_drift(self) -> DriftResult:
        """
        Compare control layer (RBAC_ROLE_DEFINITIONS) with actual Snowflake roles.
        Excludes Snowflake built-in system roles from comparison.

        Returns:
            DriftResult with missing, rogue, and aligned roles
        """
        try:
            # Get roles from control layer
            control_roles = self.role_repo.find_all()
            control_role_names = set(r.role_name for r in control_roles) if control_roles else set()

            # Get roles from Snowflake, excluding system roles
            actual_role_names = set()
            if self.executor:
                actual_provider_roles = self.executor.get_provider_roles()
                if actual_provider_roles:
                    actual_role_names = set(actual_provider_roles) - self.SYSTEM_ROLES

            # Calculate drift
            missing_roles = list(
                control_role_names - actual_role_names)  # Control has but SF doesn't
            rogue_roles = list(
                actual_role_names - control_role_names)    # SF has but control doesn't
            aligned_roles = list(control_role_names & actual_role_names)  # Both have

            # Calculate compliance score: penalize for both missing and rogue roles
            # Score = aligned roles / (control roles + rogue roles)
            # This accounts for: roles you defined but didn't deploy,
            # AND roles deployed but not approved
            total_expected = len(control_role_names) + len(rogue_roles)
            if total_expected > 0:
                compliance_score = (len(aligned_roles) / total_expected) * 100
            else:
                compliance_score = 100.0

            return DriftResult(
                missing_roles=missing_roles,
                rogue_roles=rogue_roles,
                aligned_roles=aligned_roles,
                total_control=len(control_role_names),
                total_actual=len(actual_role_names),
                compliance_score=compliance_score,
            )

        except AppError as e:
            print(f"❌ Error checking drift: {str(e)}")
            # Return zero results on error
            return DriftResult(
                missing_roles=[],
                rogue_roles=[],
                aligned_roles=[],
                total_control=0,
                total_actual=0,
                compliance_score=0.0,
            )

    def get_role_hierarchy_drift(self) -> Dict[str, Any]:
        """
        Check for drift in role hierarchy (grants).

        Returns:
            Dict with hierarchy drift information
        """
        try:
            # Get expected hierarchy from control layer
            control_roles = self.role_repo.find_all()
            expected_hierarchy: Dict[str, List[str]] = {}
            for role in control_roles:
                if role.parent_role_name:
                    if role.parent_role_name not in expected_hierarchy:
                        expected_hierarchy[role.parent_role_name] = []
                    expected_hierarchy[role.parent_role_name].append(role.role_name)

            # Get actual hierarchy from Snowflake
            actual_hierarchy = {}
            if self.executor:
                actual_hierarchy = self.executor.get_actual_role_hierarchy()

            # Compare
            hierarchy_issues = []
            for parent, children in expected_hierarchy.items():
                actual_children = set(actual_hierarchy.get(parent, []))
                expected_children = set(children)
                missing = expected_children - actual_children
                if missing:
                    hierarchy_issues.append({
                        "parent": parent,
                        "missing_children": list(missing),
                    })

            return {
                "expected_hierarchy": expected_hierarchy,
                "actual_hierarchy": actual_hierarchy,
                "issues": hierarchy_issues,
                "aligned": len(hierarchy_issues) == 0,
            }

        except AppError as e:
            print(f"❌ Error checking hierarchy drift: {str(e)}")
            return {
                "expected_hierarchy": {},
                "actual_hierarchy": {},
                "issues": [],
                "aligned": False,
            }
