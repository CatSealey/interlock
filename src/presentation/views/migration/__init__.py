"""Migration Studio page components"""

from src.presentation.views.migration.assessment import AssessmentTab
from src.presentation.views.migration.import_normalize import ImportNormalizeTab
from src.presentation.views.migration.plan_dry_run import PlanDryRunTab
from src.presentation.views.migration.staged_execution import StagedExecutionTab
from src.presentation.views.migration.cleanup import CleanupTab
from src.presentation.views.migration.sector_specific import SectorSpecificTab
from src.presentation.views.migration.post_migration import PostMigrationTab

__all__ = [
    "AssessmentTab",
    "ImportNormalizeTab",
    "PlanDryRunTab",
    "StagedExecutionTab",
    "CleanupTab",
    "SectorSpecificTab",
    "PostMigrationTab",
]
