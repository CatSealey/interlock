"""Health checks data transformation layer - converts DTOs to displayable formats (SRP)."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any


class TableDataTransformer(ABC):
    """Abstract base for transforming items to table format."""

    @abstractmethod
    def transform(self, items: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Transform items to list of dicts for st.dataframe."""
        pass


class HealthScanTransformer(TableDataTransformer):
    """Transform health scan results to table data."""

    def transform(self, results: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Convert health scan results to table format."""
        return [
            {
                "Scan": result.get("scan_type", "N/A"),
                "Status": result.get("status", "UNKNOWN"),
                "Findings": str(result.get("findings_count", 0)),
                "Severity": result.get("max_severity", "N/A"),
                "Timestamp": str(result.get("timestamp", "N/A")),
            }
            for result in results
        ]


class ViolationTransformer(TableDataTransformer):
    """Transform violations to table data."""

    def transform(self, violations: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Convert violations to table format."""
        return [
            {
                "Type": violation.get("violation_type", "UNKNOWN"),
                "Severity": violation.get("severity", "UNKNOWN"),
                "Entity": violation.get("details", {}).get("entity_name", "N/A"),
                "Issue": violation.get("description", "N/A"),
                "Remediation": violation.get("remediation", "N/A"),
            }
            for violation in violations
        ]


class InactivityViolationTransformer(TableDataTransformer):
    """Transform inactivity violations to table data."""

    def transform(self, violations: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Convert inactivity violations to table format."""
        return [
            {
                "Entity": v.get("details", {}).get("entity_name", "N/A"),
                "Type": v.get("violation_type", "UNKNOWN"),
                "Days Inactive": str(v.get("details", {}).get("days_inactive", 0)),
                "Severity": v.get("severity", "UNKNOWN"),
                "Last Activity": str(v.get("details", {}).get("last_activity", "N/A")),
                "Remediation": v.get("remediation", "N/A"),
            }
            for v in violations
        ]


class PrivilegeViolationTransformer(TableDataTransformer):
    """Transform privilege distribution violations to table data."""

    def transform(self, violations: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Convert privilege violations to table format."""
        return [
            {
                "Privilege": v.get("details", {}).get("privilege_name", "N/A"),
                "Holders": str(v.get("details", {}).get("account_holders", 0)),
                "Threshold": str(v.get("details", {}).get("threshold", 0)),
                "Status": "Over limit" if v.get("details", {}).get("account_holders", 0) > v.get("details", {}).get("threshold", 0) else "Within limits",
                "Severity": v.get("severity", "UNKNOWN"),
            }
            for v in violations
        ]


class NetworkViolationTransformer(TableDataTransformer):
    """Transform network perimeter violations to table data."""

    def transform(self, violations: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Convert network violations to table format."""
        return [
            {
                "Resource": v.get("details", {}).get("resource_name", "N/A"),
                "Type": v.get("details", {}).get("resource_type", "N/A"),
                "Exposed To": ", ".join(v.get("details", {}).get("exposed_to", [])),
                "Sensitivity": v.get("details", {}).get("sensitivity", "N/A"),
                "Severity": v.get("severity", "UNKNOWN"),
            }
            for v in violations
        ]


class ResourceViolationTransformer(TableDataTransformer):
    """Transform resource efficiency violations to table data."""

    def transform(self, violations: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Convert resource violations to table format."""
        return [
            {
                "Warehouse": v.get("details", {}).get("warehouse_name", "N/A"),
                "Current Size": v.get("details", {}).get("current_size", "N/A"),
                "Recommended": v.get("details", {}).get("recommended_size", "N/A"),
                "Monthly Cost": f"${v.get('details', {}).get('monthly_cost', 0):,.2f}",
                "Est. Savings": f"${v.get('details', {}).get('estimated_savings', 0):,.2f}",
                "Efficiency": f"{v.get('details', {}).get('efficiency_score', 0):.0f}%",
                "Severity": v.get("severity", "UNKNOWN"),
            }
            for v in violations
        ]
