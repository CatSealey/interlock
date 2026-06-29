"""Health checks result and violation table components"""

from typing import List, Optional
import streamlit as st
import pandas as pd


class HealthScanResultsTable:
    """Display health scan results in tabular format"""

    def __init__(self, key_prefix: str = "health_scan_results"):
        self.key_prefix = key_prefix

    def render(self, results: List[dict], title: str = "Health Scan Results"):
        """Render health scan results table"""
        if not results:
            st.info("No results available")
            return

        st.subheader(title)

        # Create DataFrame
        df = pd.DataFrame(results)

        # Display table
        st.dataframe(df, use_container_width=True, hide_index=True)

    def render_summary(self, health_score: float, total_violations: int,
                      critical_count: int, high_count: int, medium_count: int):
        """Render health score summary metrics"""
        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.metric(
                "Health Score",
                f"{health_score:.0f}%",
                help="Overall governance health",
            )

        with col2:
            st.metric(
                "Total Violations",
                total_violations,
                help="All severity levels",
            )

        with col3:
            st.metric(
                "Critical",
                critical_count,
                help="Require immediate action",
            )

        with col4:
            st.metric(
                "High",
                high_count,
                help="Should address soon",
            )

        with col5:
            st.metric(
                "Medium",
                medium_count,
                help="Review and plan remediation",
            )


class ViolationTable:
    """Display violations in tabular format"""

    def __init__(self, key_prefix: str = "violation_table"):
        self.key_prefix = key_prefix

    def render(self, violations: List[dict], title: str = "Violations"):
        """Render violations table"""
        if not violations:
            st.info("No violations found")
            return

        st.subheader(title)

        # Create DataFrame
        df = pd.DataFrame(violations)

        # Display table with severity-based styling
        st.dataframe(df, use_container_width=True, hide_index=True)

    def render_severity_filtered(self, violations: List[dict], severity: str):
        """Render violations filtered by severity"""
        filtered = [v for v in violations if v.get("severity") == severity]

        if not filtered:
            st.info(f"No {severity} violations found")
            return

        st.subheader(f"{severity} Violations")

        # Create DataFrame
        df = pd.DataFrame(filtered)

        # Color code based on severity
        severity_colors = {
            "CRITICAL": "red",
            "HIGH": "orange",
            "MEDIUM": "yellow",
            "LOW": "blue",
            "INFO": "gray",
        }

        st.dataframe(df, use_container_width=True, hide_index=True)

    def render_inactivity_violations(self, violations: List[dict]):
        """Render inactivity/dormancy violations"""
        if not violations:
            st.info("No inactivity violations found")
            return

        st.subheader("Inactivity & Dormancy Violations")

        # Extract relevant fields
        display_data = []
        for v in violations:
            display_data.append({
                "Entity": v.get("details", {}).get("entity_name", "N/A"),
                "Type": v.get("violation_type", "UNKNOWN"),
                "Days Inactive": v.get("details", {}).get("days_inactive", 0),
                "Severity": v.get("severity", "UNKNOWN"),
                "Last Activity": v.get("details", {}).get("last_activity", "N/A"),
                "Remediation": v.get("remediation", "N/A"),
            })

        df = pd.DataFrame(display_data)
        st.dataframe(df, use_container_width=True, hide_index=True)

    def render_privilege_violations(self, violations: List[dict]):
        """Render privilege distribution violations"""
        if not violations:
            st.info("No privilege violations found")
            return

        st.subheader("Privilege Distribution Violations")

        # Extract relevant fields
        display_data = []
        for v in violations:
            display_data.append({
                "Privilege": v.get("details", {}).get("privilege_name", "N/A"),
                "Holders": v.get("details", {}).get("account_holders", 0),
                "Threshold": v.get("details", {}).get("threshold", 0),
                "Severity": v.get("severity", "UNKNOWN"),
                "Status": "Over limit" if v.get("details", {}).get("account_holders", 0) >
                         v.get("details", {}).get("threshold", 0) else "Within limits",
            })

        df = pd.DataFrame(display_data)
        st.dataframe(df, use_container_width=True, hide_index=True)

    def render_network_violations(self, violations: List[dict]):
        """Render network perimeter violations"""
        if not violations:
            st.info("No network violations found")
            return

        st.subheader("Network & Data Share Violations")

        # Extract relevant fields
        display_data = []
        for v in violations:
            display_data.append({
                "Resource": v.get("details", {}).get("resource_name", "N/A"),
                "Type": v.get("details", {}).get("resource_type", "N/A"),
                "Exposed To": ", ".join(v.get("details", {}).get("exposed_to", [])),
                "Sensitivity": v.get("details", {}).get("sensitivity", "N/A"),
                "Severity": v.get("severity", "UNKNOWN"),
            })

        df = pd.DataFrame(display_data)
        st.dataframe(df, use_container_width=True, hide_index=True)

    def render_resource_violations(self, violations: List[dict]):
        """Render resource efficiency violations"""
        if not violations:
            st.info("No resource violations found")
            return

        st.subheader("Resource Efficiency Violations")

        # Extract relevant fields
        display_data = []
        for v in violations:
            display_data.append({
                "Warehouse": v.get("details", {}).get("warehouse_name", "N/A"),
                "Current Size": v.get("details", {}).get("current_size", "N/A"),
                "Recommended": v.get("details", {}).get("recommended_size", "N/A"),
                "Monthly Cost": f"${v.get('details', {}).get('monthly_cost', 0):,.2f}",
                "Est. Savings": f"${v.get('details', {}).get('estimated_savings', 0):,.2f}",
                "Efficiency": f"{v.get('details', {}).get('efficiency_score', 0):.0f}%",
                "Severity": v.get("severity", "UNKNOWN"),
            })

        df = pd.DataFrame(display_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
