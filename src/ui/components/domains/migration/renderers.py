"""Migration rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
import streamlit as st


class TableRenderer(ABC):
    """Abstract renderer for tables."""

    @abstractmethod
    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table with data."""
        pass


class StreamlitTableRenderer(TableRenderer):
    """Render tables using Streamlit."""

    def __init__(self, use_container_width: bool = True) -> None:
        self.use_container_width = use_container_width

    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table using st.dataframe."""
        st.dataframe(
            data=data,
            width='stretch' if self.use_container_width else 'content',
            hide_index=True,
        )


class DetailRenderer(ABC):
    """Abstract renderer for detail views."""

    @abstractmethod
    def render_detail(self, item: Dict[str, Any]) -> None:
        """Render detail view for an item."""
        pass


class MigrationPlanDetailRenderer(DetailRenderer):
    """Render migration plan detail views."""

    def render_detail(self, plan: Dict[str, Any]) -> None:
        """Render migration plan details."""
        st.subheader(f"📋 {plan.get('plan_name', 'Plan')}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Source", plan.get("source_system", "—"))
        with col2:
            st.metric("Target", plan.get("target_system", "—"))
        with col3:
            st.metric("Status", plan.get("status", "—"))

        st.markdown(f"**Progress:** {plan.get('progress', 0)}%")

        if plan.get("business_owner"):
            st.markdown(f"**Owner:** {plan.get('business_owner')}")

        if plan.get("description"):
            st.markdown(f"**Description:** {plan.get('description')}")


class AssessmentDetailRenderer(DetailRenderer):
    """Render assessment detail views."""

    def render_detail(self, assessment: Dict[str, Any]) -> None:
        """Render assessment details."""
        st.subheader("📊 Assessment Results")

        findings = assessment.get("findings", [])
        if findings:
            st.write(f"**Total Findings:** {len(findings)}")
            for finding in findings:
                st.markdown(f"- **{finding.get('title', 'Finding')}** ({finding.get('severity', 'INFO')}): {finding.get('description', '')}")
        else:
            st.success("No findings detected")


class PhaseDetailRenderer(DetailRenderer):
    """Render phase detail views."""

    def render_detail(self, phase: Dict[str, Any]) -> None:
        """Render phase details."""
        st.subheader(f"🎯 Phase {phase.get('number', '?')}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Status", phase.get("status", "—"))
        with col2:
            st.metric("Completion", f"{phase.get('completion', 0)}%")
        with col3:
            st.metric("Risk Level", phase.get("risk_level", "—"))

        if phase.get("description"):
            st.markdown(f"**Description:** {phase.get('description')}")

        st.markdown(f"**Duration:** {phase.get('duration_days', 0)} days")
        st.markdown(f"**Rollback:** {'Yes' if phase.get('is_reversible') else 'No'}")


class ValidationDetailRenderer(DetailRenderer):
    """Render validation detail views."""

    def render_detail(self, validation: Dict[str, Any]) -> None:
        """Render validation details."""
        st.subheader(f"🔍 {validation.get('check_type', 'Validation')}")

        status = "✅ PASS" if validation.get("passed") else "❌ FAIL"
        st.metric("Status", status)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Before:** {validation.get('before_value', '—')}")
        with col2:
            st.markdown(f"**After:** {validation.get('after_value', '—')}")

        if validation.get("affected_users"):
            st.write(f"**Affected Users:** {len(validation.get('affected_users', []))}")

        if validation.get("errors"):
            st.error(f"**Errors:** {len(validation.get('errors', []))}")


class RoleMappingDetailRenderer(DetailRenderer):
    """Render role mapping detail views."""

    def render_detail(self, mapping: Dict[str, Any]) -> None:
        """Render role mapping details."""
        st.subheader(f"🏷️  {mapping.get('legacy_role_name', 'Role')} → {mapping.get('interlock_role_name', 'Role')}")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Type", mapping.get("interlock_type", "—"))
        with col2:
            conflict_status = "⚠️  Yes" if mapping.get("naming_conflict") else "✅ No"
            st.metric("Conflict", conflict_status)

        if mapping.get("parent_role"):
            st.markdown(f"**Parent Role:** {mapping.get('parent_role')}")


class FormRenderer(ABC):
    """Abstract renderer for forms."""

    @abstractmethod
    def render_form(self, **kwargs) -> Dict[str, Union[str, int, None]]:
        """Render form and return submitted data."""
        pass


class MigrationPlanFormRenderer(FormRenderer):
    """Render migration plan creation form."""

    def render_form(self, **kwargs) -> Dict[str, Any]:
        """Render migration plan form fields."""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Plan Details")

            plan_name = st.text_input(
                "Plan Name",
                placeholder="Legacy RBAC to InterLock",
                help="Name of the migration plan",
                key=kwargs.get("name_key", "plan_name"),
            )

            source_system = st.text_input(
                "Source System",
                placeholder="Legacy RBAC System",
                help="Name of the legacy system",
                key=kwargs.get("source_key", "source_system"),
            )

        with col2:
            st.subheader("Target System")

            target_system = st.text_input(
                "Target System",
                placeholder="InterLock",
                help="Name of the target system",
                key=kwargs.get("target_key", "target_system"),
            )

            business_owner = st.text_input(
                "Business Owner Email",
                placeholder="governance@company.com",
                help="Email of business owner",
                key=kwargs.get("owner_key", "business_owner"),
            )

        description = st.text_area(
            "Description",
            placeholder="Migration plan details...",
            help="Detailed description of migration plan",
            key=kwargs.get("description_key", "description"),
        )

        return {
            "plan_name": plan_name,
            "source_system": source_system,
            "target_system": target_system,
            "business_owner": business_owner,
            "description": description,
        }


class AssessmentScopeFormRenderer(FormRenderer):
    """Render assessment scope selection form."""

    def render_form(self, **kwargs) -> Dict[str, Any]:
        """Render assessment scope selection."""
        st.subheader("Select Assessment Scope")

        assessment_types = st.multiselect(
            "Assessment Types",
            options=[
                "ACCOUNT_ROLES",
                "DATABASE_ROLES",
                "USER_ASSIGNMENTS",
                "PRIVILEGES",
                "RLS_POLICIES",
                "MASKING_POLICIES",
                "NETWORK_POLICIES",
                "WAREHOUSES",
            ],
            default=["ACCOUNT_ROLES", "DATABASE_ROLES", "USER_ASSIGNMENTS"],
            key=kwargs.get("scope_key", "assessment_types"),
        )

        return {"assessment_types": assessment_types}


class PhaseExecutionFormRenderer(FormRenderer):
    """Render phase execution form."""

    def render_form(self, available_phases: Optional[List[Dict[str, Any]]] = None, **kwargs) -> Dict[str, Any]:
        """Render phase execution form."""
        st.subheader("Phase Execution")

        if not available_phases:
            st.info("No phases available for execution")
            return None

        phase_options = {
            p.get("number"): p.get("description", f"Phase {p.get('number')}")
            for p in available_phases
        }

        phase_number = st.selectbox(
            "Select Phase",
            options=list(phase_options.keys()),
            format_func=lambda x: phase_options[x],
            key=kwargs.get("phase_key", "phase_number"),
        )

        col1, col2 = st.columns(2)

        with col1:
            confirm = st.checkbox(
                "I confirm this phase is ready for execution",
                key=kwargs.get("confirm_key", "confirm"),
            )

        with col2:
            if st.button("Execute Phase", key=kwargs.get("execute_key", "execute")):
                if confirm:
                    return {"phase_number": phase_number, "confirmed": True}

        return None


class ValidationCheckFormRenderer(FormRenderer):
    """Render validation check selection form."""

    def render_form(self, **kwargs) -> Dict[str, Any]:
        """Render validation check selection."""
        st.subheader("Select Validation Checks")

        check_types = st.multiselect(
            "Validation Checks",
            options=[
                "CYCLE_DETECTION",
                "PARENT_VALIDATION",
                "ORPHAN_DETECTION",
                "PRIVILEGE_CONFLICT",
                "NAMING_CONFLICT",
                "PERMISSIONS_MATCH",
                "SOD_COMPLIANCE",
                "ACCESS_STABILITY",
            ],
            default=[
                "PERMISSIONS_MATCH",
                "SOD_COMPLIANCE",
                "ACCESS_STABILITY",
            ],
            key=kwargs.get("checks_key", "check_types"),
        )

        return {"check_types": check_types}
