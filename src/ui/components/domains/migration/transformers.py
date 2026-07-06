"""Migration data transformation layer - converts DTOs to displayable formats (SRP)."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Union


class TableDataTransformer(ABC):
    """Abstract base for transforming items to table format."""

    @abstractmethod
    def transform(self, items: Union[List[Dict[str, Any]], Dict[str, Any]]) -> List[Dict[str, str]]:
        """Transform items to list of dicts for st.dataframe."""
        pass


class MigrationPlanTransformer(TableDataTransformer):
    """Transform migration plans to table data."""

    def transform(self, plans: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Convert plans to table format."""
        return [
            {
                "📋 Plan Name": p.get("plan_name", "—"),
                "📤 Source": p.get("source_system", "—"),
                "📥 Target": p.get("target_system", "—"),
                "✅ Status": p.get("status", "—"),
                "📊 Progress": f"{p.get('progress', 0)}%",
                "👤 Owner": p.get("business_owner", "—"),
            }
            for p in plans
        ]


class AssessmentResultsTransformer(TableDataTransformer):
    """Transform assessment results to table data."""

    def transform(self, assessment: Dict[str, Any]) -> List[Dict[str, str]]:
        """Convert assessment findings to table format."""
        findings_data = assessment.get("findings", [])
        return [
            {
                "🏷️  Type": f.get("type", "Unknown"),
                "⚠️  Severity": f.get("severity", "INFO"),
                "📝 Title": f.get("title", ""),
                "📄 Description": f.get("description", ""),
                "🔢 Count": str(f.get("count", 0)),
            }
            for f in findings_data
        ]


class PhaseProgressTransformer(TableDataTransformer):
    """Transform phase progress to table data."""

    def transform(self, phases: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Convert phases to table format."""
        return [
            {
                "🎯 Phase": f"Phase {p.get('number', '?')}",
                "📝 Description": p.get("description", ""),
                "⏱️  Duration": f"{p.get('duration_days', 0)} days",
                "⚠️  Risk": p.get("risk_level", "MEDIUM"),
                "✅ Status": p.get("status", "NOT_STARTED"),
                "📊 Completion": f"{p.get('completion', 0)}%",
                "🔄 Rollback": "Yes" if p.get("is_reversible") else "No",
            }
            for p in phases
        ]


class ValidationResultsTransformer(TableDataTransformer):
    """Transform validation results to table data."""

    def transform(self, validations: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Convert validations to table format."""
        return [
            {
                "🔍 Check Type": v.get("check_type", "Unknown"),
                "✅ Status": "PASS" if v.get("passed") else "FAIL",
                "📊 Before": str(v.get("before_value", "—")),
                "📊 After": str(v.get("after_value", "—")),
                "👥 Affected": str(len(v.get("affected_users", []))),
                "❌ Errors": str(len(v.get("errors", []))),
            }
            for v in validations
        ]


class RoleMappingTransformer(TableDataTransformer):
    """Transform role mappings to table data."""

    def transform(self, mappings: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Convert role mappings to table format."""
        return [
            {
                "🏷️  Legacy Role": m.get("legacy_role_name", ""),
                "🏷️  InterLock Role": m.get("interlock_role_name", ""),
                "📦 Type": m.get("interlock_type", ""),
                "👶 Parent": m.get("parent_role", "—"),
                "⚠️  Conflict": "Yes" if m.get("naming_conflict") else "No",
            }
            for m in mappings
        ]
