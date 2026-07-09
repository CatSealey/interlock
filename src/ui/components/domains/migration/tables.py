"""Migration table components (SOLID-compliant refactor)

Architecture:
- Transformers: Convert DTOs → display format (SRP)
- Renderers: Render display format → UI (OCP/DIP)
- Components: Orchestrate transformers + renderers (LSP)

Benefits:
- ✓ Single responsibility: each class has one reason to change
- ✓ Open for extension: new renderers don't modify existing code
- ✓ Liskov compliant: all render() methods consistent
- ✓ No interface bloat: interfaces focused on actual needs
- ✓ Testable: can mock renderers without Streamlit
"""

from typing import Optional, List, Dict, Any
import streamlit as st
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.migration.transformers import (
    TableDataTransformer,
    MigrationPlanTransformer,
    AssessmentResultsTransformer,
    PhaseProgressTransformer,
    ValidationResultsTransformer,
    RoleMappingTransformer,
)
from src.ui.components.domains.migration.renderers import (
    TableRenderer,
    DetailRenderer,
    StreamlitTableRenderer,
    MigrationPlanDetailRenderer,
    AssessmentDetailRenderer,
    PhaseDetailRenderer,
    ValidationDetailRenderer,
    RoleMappingDetailRenderer,
)


class MigrationPlanTable(BaseComponent):
    """Display migration plans - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "migration_plans_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or MigrationPlanTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or MigrationPlanDetailRenderer()

    def render(self, plans: Optional[List[Dict[str, Any]]] = None) -> None:
        """Render table of migration plans."""
        if not plans:
            st.info("No migration plans found")
            return

        table_data = self.transformer.transform(plans)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, plan: Dict[str, Any]) -> None:
        """Render detailed view of migration plan."""
        self.detail_renderer.render_detail(plan)


class AssessmentResultsTable(BaseComponent):
    """Display assessment results - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "assessment_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or AssessmentResultsTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or AssessmentDetailRenderer()

    def render(self, assessment: Optional[Dict[str, Any]] = None) -> None:
        """Render assessment findings."""
        if not assessment:
            st.info("No assessment results available")
            return

        st.subheader("Assessment Findings")

        table_data = self.transformer.transform(assessment)

        if table_data:
            self.table_renderer.render_table(table_data)
        else:
            st.success("No findings detected")

    def render_detailed(self, assessment: Dict[str, Any]) -> None:
        """Render detailed assessment view."""
        self.detail_renderer.render_detail(assessment)


class PhaseProgressTable(BaseComponent):
    """Display phase progress - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "phases_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or PhaseProgressTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or PhaseDetailRenderer()

    def render(self, phases: Optional[List[Dict[str, Any]]] = None) -> None:
        """Render table of phase progress."""
        if not phases:
            st.info("No phases found")
            return

        table_data = self.transformer.transform(phases)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, phase: Dict[str, Any]) -> None:
        """Render detailed phase view."""
        self.detail_renderer.render_detail(phase)


class ValidationResultsTable(BaseComponent):
    """Display validation results - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "validations_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or ValidationResultsTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or ValidationDetailRenderer()

    def render(self, validations: Optional[List[Dict[str, Any]]] = None) -> None:
        """Render table of validation results."""
        if not validations:
            st.info("No validation results available")
            return

        table_data = self.transformer.transform(validations)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, validation: Dict[str, Any]) -> None:
        """Render detailed validation view."""
        self.detail_renderer.render_detail(validation)


class RoleMappingTable(BaseComponent):
    """Display role mappings - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "mappings_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or RoleMappingTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or RoleMappingDetailRenderer()

    def render(self, mappings: Optional[List[Dict[str, Any]]] = None) -> None:
        """Render table of role mappings."""
        if not mappings:
            st.info("No role mappings available")
            return

        table_data = self.transformer.transform(mappings)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, mapping: Dict[str, Any]) -> None:
        """Render detailed mapping view."""
        self.detail_renderer.render_detail(mapping)
