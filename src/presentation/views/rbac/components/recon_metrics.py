"""Reconciliation Metrics component for drift analysis"""

import streamlit as st
from typing import Any
from src.presentation.views.rbac.base import RBACComponent

class ReconMetrics(RBACComponent):
    """Component for displaying high-level drift metrics"""

    def render(self, result: Any) -> None:
        """Display reconciliation metrics"""
        st.divider()
        col1, col2, col3, col4 = st.columns(4)
        
        # Color coding score
        score_color = "normal"
        if result.compliance_score < 70: score_color = "inverse"
        elif result.compliance_score < 100: score_color = "off"

        col1.metric("Compliance Score", f"{result.compliance_score:.1f}%", delta=f"{result.compliance_score-100:.1f}%", delta_color=score_color)
        col2.metric("Managed Roles", result.total_control)
        col3.metric("Rogue Roles", len(result.rogue_roles), delta=len(result.rogue_roles), delta_color="inverse")
        col4.metric("Missing Roles", len(result.missing_roles), delta=len(result.missing_roles), delta_color="inverse")
