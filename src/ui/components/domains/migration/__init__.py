"""Migration domain components - SOLID-compliant architecture."""

from src.ui.components.domains.migration.tables import (
    MigrationPlanTable,
    AssessmentResultsTable,
    PhaseProgressTable,
    ValidationResultsTable,
    RoleMappingTable,
)
from src.ui.components.domains.migration.forms import (
    MigrationPlanForm,
    AssessmentScopeForm,
    PhaseExecutionForm,
    ValidationCheckForm,
)
from src.ui.components.domains.migration.transformers import (
    MigrationPlanTransformer,
    AssessmentResultsTransformer,
    PhaseProgressTransformer,
    ValidationResultsTransformer,
    RoleMappingTransformer,
)
from src.ui.components.domains.migration.renderers import (
    StreamlitTableRenderer,
    MigrationPlanDetailRenderer,
    AssessmentDetailRenderer,
    PhaseDetailRenderer,
    ValidationDetailRenderer,
    RoleMappingDetailRenderer,
    MigrationPlanFormRenderer,
    AssessmentScopeFormRenderer,
    PhaseExecutionFormRenderer,
    ValidationCheckFormRenderer,
)

__all__ = [
    # Tables
    "MigrationPlanTable",
    "AssessmentResultsTable",
    "PhaseProgressTable",
    "ValidationResultsTable",
    "RoleMappingTable",
    # Forms
    "MigrationPlanForm",
    "AssessmentScopeForm",
    "PhaseExecutionForm",
    "ValidationCheckForm",
    # Transformers
    "MigrationPlanTransformer",
    "AssessmentResultsTransformer",
    "PhaseProgressTransformer",
    "ValidationResultsTransformer",
    "RoleMappingTransformer",
    # Renderers
    "StreamlitTableRenderer",
    "MigrationPlanDetailRenderer",
    "AssessmentDetailRenderer",
    "PhaseDetailRenderer",
    "ValidationDetailRenderer",
    "RoleMappingDetailRenderer",
    "MigrationPlanFormRenderer",
    "AssessmentScopeFormRenderer",
    "PhaseExecutionFormRenderer",
    "ValidationCheckFormRenderer",
]
