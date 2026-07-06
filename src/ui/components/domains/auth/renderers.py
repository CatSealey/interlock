"""Auth rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Dict, List, Union
import streamlit as st
from src.domain.contracts.auth_network import (
    NetworkPolicyDTO,
    AuthenticationPolicyDTO,
)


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
    def render_detail(self, item: Union[NetworkPolicyDTO, AuthenticationPolicyDTO]) -> None:
        """Render detail view for an item."""
        pass


class NetworkPolicyDetailRenderer(DetailRenderer):
    """Render network policy detail views."""

    def render_detail(self, policy: NetworkPolicyDTO) -> None:
        """Render network policy details."""
        st.subheader(f"🔒 {policy.policy_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Policy Type", policy.policy_type)
        with col2:
            st.metric("Status", "Active" if policy.is_enabled else "Inactive")
        with col3:
            st.metric("Created By", policy.created_by or "System")

        if policy.description:
            st.markdown(f"**Description:** {policy.description}")


class AuthenticationPolicyDetailRenderer(DetailRenderer):
    """Render authentication policy detail views."""

    def render_detail(self, policy: AuthenticationPolicyDTO) -> None:
        """Render authentication policy details."""
        st.subheader(f"🔐 {policy.policy_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("MFA Required", "Yes" if policy.requires_mfa else "No")
        with col2:
            st.metric("SSO Required", "Yes" if policy.requires_sso else "No")
        with col3:
            st.metric("IP Restricted", "Yes" if policy.ip_restricted else "No")

        if policy.description:
            st.markdown(f"**Description:** {policy.description}")
