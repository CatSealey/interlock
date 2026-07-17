"""Shared utilities and constants for RBAC components"""

from typing import Dict
import streamlit as st
from src.domain.rbac.hierarchy_visualization import HierarchyNode

# Protected roles that can never be altered
PROTECTED_ROLES: set[str] = {"ACCOUNTADMIN", "SECURITYADMIN", "USERADMIN", "SYSADMIN", "PUBLIC"}

# Role suffix rules
ROLE_SUFFIXES: Dict[str, str] = {
    "_DB_OWN": "Database Owner",
    "_SCH_OWN": "Schema Owner",
    "_DATA_ENG": "Data Engineer",
    "_DATA_ANALYST": "Data Analyst",
    "_APP_PROD": "Application Production",
    "_SEC_AUDIT": "Security Auditor",
}


def display_hierarchy_node(node: HierarchyNode, prefix: str = "") -> None:
    """
    Recursively display hierarchy node in Streamlit.

    Args:
        node: The hierarchy node to display
        prefix: Prefix for tree formatting
    """
    scope_icon = {"ACCOUNT": "👤", "DATABASE": "🗄️", "SCHEMA": "📁"}.get(node.role_scope, "")
    if node.is_root:
        st.write(f"📦 **{scope_icon} {node.role_name}** (root)")
    else:
        st.write(f"{prefix}└─ {scope_icon} {node.role_name}")

    for i, child in enumerate(node.children):
        is_last = i == len(node.children) - 1
        child_prefix = prefix + ("   " if is_last else "│  ")
        display_hierarchy_node(child, child_prefix)
