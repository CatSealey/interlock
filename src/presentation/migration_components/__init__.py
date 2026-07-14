"""Migration Studio page components"""

from src.presentation.migration_components.assessment import AssessmentTab
from src.presentation.migration_components.import_normalize import ImportNormalizeTab
from src.presentation.migration_components.plan_dry_run import PlanDryRunTab
from src.presentation.migration_components.staged_execution import StagedExecutionTab
from src.presentation.migration_components.cleanup import CleanupTab
from src.presentation.migration_components.sector_specific import SectorSpecificTab
from src.presentation.migration_components.post_migration import PostMigrationTab

__all__ = [
    "AssessmentTab",
    "ImportNormalizeTab",
    "PlanDryRunTab",
    "StagedExecutionTab",
    "CleanupTab",
    "SectorSpecificTab",
    "PostMigrationTab",
]
