"""Service Accounts & Non-Human Identities tab component"""

import logging
from typing import Any, List

import streamlit as st

from src.domain.user.governance_contracts import (
    BATCH_CADENCE_ANNUAL,
    BATCH_CADENCE_CONTINUOUS,
    BATCH_CADENCE_DAILY,
    BATCH_CADENCE_QUARTERLY,
    ServiceAccountDTO,
    ServiceAccountRegistrationDTO,
)
from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)

CADENCES = [
    BATCH_CADENCE_CONTINUOUS,
    BATCH_CADENCE_DAILY,
    BATCH_CADENCE_QUARTERLY,
    BATCH_CADENCE_ANNUAL,
]


class ServiceAccountsTab(StreamlitComponent):
    """Registry, login guard and compute attribution for non-human identities"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Service Accounts tab"""
        st.markdown("#### Service Accounts & Non-Human Identities")
        st.markdown(
            "Classification, application owner mapping and compute cost attribution"
        )

        service = self._service()
        if service is None:
            st.warning("Service account governance is unavailable.")
            return

        accounts = self._load_accounts(service)
        self._render_summary(service)
        self._render_inventory(accounts)
        self._render_workbench(service, accounts)

    # ------------------------------------------------------------------
    # SECTIONS
    # ------------------------------------------------------------------

    def _render_summary(self, service: Any) -> None:
        """Header metrics for the tab"""
        result = service.get_summary()
        if not result.is_success() or result.value is None:
            st.info("No service account metrics available yet.")
            return

        summary = result.value
        columns = st.columns(5)
        columns[0].metric("Service Principals", summary.service_principals)
        columns[1].metric("Key-Pair Auth", summary.key_pair_authenticated)
        columns[2].metric("Interactive Logins", summary.interactive_logins_detected)
        columns[3].metric("Missing Owner", summary.unregistered_owners)
        columns[4].metric("Monthly Credits", f"{summary.total_monthly_credits:,.1f}")

    def _render_inventory(self, accounts: List[ServiceAccountDTO]) -> None:
        """Inventory table of non-human identities"""
        st.markdown("##### Service Account Inventory")
        if not accounts:
            st.info("No non-human identities found in the account.")
            return

        st.dataframe(
            [
                {
                    "Account": account.account_name,
                    "Integration": account.integration_tool or "unregistered",
                    "Application Owner": account.application_owner or "unassigned",
                    "Auth Mode": account.auth_mode,
                    "Monthly Burn": account.monthly_credit_burn,
                    "Risk": account.risk,
                }
                for account in accounts
            ],
            width="stretch",
            hide_index=True,
        )

    def _render_workbench(self, service: Any, accounts: List[ServiceAccountDTO]) -> None:
        """Registration and remediation actions for one account"""
        if not accounts:
            return

        st.markdown("##### Non-Human Governance Workbench")
        names = [account.account_name for account in accounts]
        selected_name = st.selectbox(
            "Service Account", options=names, key="service_account_select"
        )
        account = next((a for a in accounts if a.account_name == selected_name), None)
        if account is None:
            return

        for finding in account.findings:
            st.warning(finding)

        owner = st.text_input(
            "Application Owner",
            value=account.application_owner or "",
            key="service_account_owner",
        )
        business_unit = st.text_input(
            "Business Unit",
            value=account.business_unit or "",
            key="service_account_business_unit",
        )
        integration_tool = st.text_input(
            "Target Integration",
            value=account.integration_tool or "",
            key="service_account_tool",
        )
        cadence = st.selectbox(
            "Pipeline Cadence",
            options=CADENCES,
            index=CADENCES.index(account.batch_cadence)
            if account.batch_cadence in CADENCES
            else 0,
            key="service_account_cadence",
        )
        public_key = st.text_area(
            "RSA Public Key (for key-pair conversion)",
            key="service_account_public_key",
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("📋 Preview Remediation", key="service_account_preview_btn"):
                plan = service.build_remediation_plan(
                    account.account_name, public_key or None
                )
                if plan.is_success() and plan.value is not None:
                    for blocker in plan.value.blockers:
                        st.error(blocker)
                    for warning in plan.value.warnings:
                        st.warning(warning)
                    if plan.value.statements:
                        st.code(plan.value.script, language="sql")
                else:
                    st.error(plan.error_message)

        with col2:
            if st.button("🔐 Enforce Policies", key="service_account_enforce_btn"):
                outcome = service.enforce_policies(
                    account.account_name, public_key or None
                )
                if outcome.is_success():
                    st.success("Non-human policies enforced")
                else:
                    st.error(outcome.error_message)

        with col3:
            label = (
                "👤 Re-assign Owner" if account.is_registered else "➕ Register Account"
            )
            if st.button(label, key="service_account_register_btn"):
                result = (
                    service.reassign_owner(account.account_name, owner, business_unit)
                    if account.is_registered
                    else service.register_account(
                        ServiceAccountRegistrationDTO(
                            account_name=account.account_name,
                            integration_tool=integration_tool,
                            application_owner=owner,
                            business_unit=business_unit,
                            batch_cadence=cadence,
                        )
                    )
                )
                if result.is_success():
                    st.success("Registry updated")
                else:
                    st.error(result.error_message)

    # ------------------------------------------------------------------
    # INTERNALS
    # ------------------------------------------------------------------

    def _service(self) -> Any:
        """The service-account service from the container, if wired"""
        try:
            return self.container.get("service_account_service")
        except AppError:
            logger.exception("Service account service unavailable")
            return None

    def _load_accounts(self, service: Any) -> List[ServiceAccountDTO]:
        """Inventory rows, or an empty list when the lookup fails"""
        result = service.get_inventory()
        if result.is_success() and result.value is not None:
            return list(result.value)
        st.warning(result.error_message or "Could not load service accounts")
        return []
