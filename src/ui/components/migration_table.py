"""Migration table components"""

from typing import List, Dict, Any
import streamlit as st
import pandas as pd
from src.ui.components.base import BaseTable


class MigrationPlanTable(BaseTable):
    """Table for displaying migration plans"""

    def __init__(self, plans: List[Dict[str, Any]] = None, key_prefix: str = "migration_plans_table"):
        super().__init__(key_prefix)
        self.plans = plans or []

    def _render_table(self) -> Any:
        """Render migration plans table"""
        if not self.plans:
            st.info("No migration plans found")
            return None

        df = pd.DataFrame([
            {
                "Plan Name": p.get("plan_name"),
                "Source": p.get("source_system"),
                "Target": p.get("target_system"),
                "Status": p.get("status"),
                "Progress": f"{p.get('progress', 0)}%",
                "Owner": p.get("business_owner", "-"),
            }
            for p in self.plans
        ])

        st.dataframe(df, use_container_width=True)
        return df


class AssessmentResultsTable(BaseTable):
    """Table for displaying assessment results"""

    def __init__(self, assessment: Dict[str, Any] = None, key_prefix: str = "assessment_table"):
        super().__init__(key_prefix)
        self.assessment = assessment or {}

    def _render_table(self) -> Any:
        """Render assessment results table"""
        if not self.assessment:
            st.info("No assessment results available")
            return None

        st.subheader("Assessment Findings")

        findings_data = [
            {
                "Type": f.get("type", "Unknown"),
                "Severity": f.get("severity", "INFO"),
                "Title": f.get("title", ""),
                "Description": f.get("description", ""),
                "Count": f.get("count", 0),
            }
            for f in self.assessment.get("findings", [])
        ]

        if findings_data:
            df = pd.DataFrame(findings_data)
            st.dataframe(df, use_container_width=True)
            return df
        else:
            st.success("No findings detected")
            return None


class PhaseProgressTable(BaseTable):
    """Table for displaying phase progress"""

    def __init__(self, phases: List[Dict[str, Any]] = None, key_prefix: str = "phases_table"):
        super().__init__(key_prefix)
        self.phases = phases or []

    def _render_table(self) -> Any:
        """Render phase progress table"""
        if not self.phases:
            st.info("No phases found")
            return None

        df = pd.DataFrame([
            {
                "Phase": f"Phase {p.get('number')}",
                "Description": p.get("description", ""),
                "Duration": f"{p.get('duration_days', 0)} days",
                "Risk Level": p.get("risk_level", "MEDIUM"),
                "Status": p.get("status", "NOT_STARTED"),
                "Completion": f"{p.get('completion', 0)}%",
                "Rollback": "Yes" if p.get("is_reversible") else "No",
            }
            for p in self.phases
        ])

        st.dataframe(df, use_container_width=True)
        return df


class ValidationResultsTable(BaseTable):
    """Table for displaying validation results"""

    def __init__(self, validations: List[Dict[str, Any]] = None, key_prefix: str = "validations_table"):
        super().__init__(key_prefix)
        self.validations = validations or []

    def _render_table(self) -> Any:
        """Render validation results table"""
        if not self.validations:
            st.info("No validation results available")
            return None

        df = pd.DataFrame([
            {
                "Check Type": v.get("check_type", "Unknown"),
                "Status": "PASS" if v.get("passed") else "FAIL",
                "Before": v.get("before_value", "-"),
                "After": v.get("after_value", "-"),
                "Affected Count": len(v.get("affected_users", [])),
                "Errors": len(v.get("errors", [])),
            }
            for v in self.validations
        ])

        st.dataframe(df, use_container_width=True)
        return df


class RoleMappingTable(BaseTable):
    """Table for displaying role mappings"""

    def __init__(self, mappings: List[Dict[str, Any]] = None, key_prefix: str = "mappings_table"):
        super().__init__(key_prefix)
        self.mappings = mappings or []

    def _render_table(self) -> Any:
        """Render role mappings table"""
        if not self.mappings:
            st.info("No role mappings available")
            return None

        df = pd.DataFrame([
            {
                "Legacy Role": m.get("legacy_role_name", ""),
                "GovSphere Role": m.get("govsphere_role_name", ""),
                "Type": m.get("govsphere_type", ""),
                "Parent Role": m.get("parent_role", "-"),
                "Conflict": "Yes" if m.get("naming_conflict") else "No",
            }
            for m in self.mappings
        ])

        st.dataframe(df, use_container_width=True)
        return df
