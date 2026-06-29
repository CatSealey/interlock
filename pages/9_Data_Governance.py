"""
Data Governance v2 - Refactored using 4-layer SOLID architecture

Features:
- Asset Catalog Management
- Data Lineage Tracking
- Classification & Sensitivity Tracking
- Quality Metrics Dashboard
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from uuid import uuid4

# ============================================================================
# IMPORTS
# ============================================================================

# Domain layer
from src.domain.data_governance.models import DataAsset, LineageFlow, Classification, QualityMetric
from src.domain.data_governance.validators import DataGovernanceValidator
from src.domain.data_governance.services import DataGovernanceService

# Infrastructure layer
from src.infrastructure.data_governance.repository import (
    AssetRepositoryImpl,
    LineageRepositoryImpl,
    ClassificationRepositoryImpl,
    QualityMetricRepositoryImpl,
)
from src.infrastructure.persistence.streamlit_state_store import StreamlitStateStore

# Application layer
from src.application.data_governance_use_cases import (
    RegisterAssetUseCase,
    RegisterAssetRequest,
    TrackLineageUseCase,
    TrackLineageRequest,
    RecordQualityMetricUseCase,
    RecordQualityMetricRequest,
    ListAssetsUseCase,
    GetAssetQualityUseCase,
)

# UI components
from src.ui.components.data_governance_form import (
    AssetRegistrationForm,
    LineageTrackingForm,
    QualityMetricForm,
)
from src.ui.components.data_governance_table import (
    AssetCatalogTable,
    LineageVisualizationTable,
    QualityMetricsTable,
    SensitivityAssessmentTable,
)

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.title("📊 Data Governance")
st.markdown("""
Manage data assets, track lineage, classify data sensitivity, and monitor data quality.
""")

# ============================================================================
# DEPENDENCY INJECTION & INITIALIZATION
# ============================================================================

def initialize_services():
    """Initialize all services and repositories"""
    # Create state store
    state_store = StreamlitStateStore(namespace="data_governance")

    # Create repositories
    asset_repo = AssetRepositoryImpl(state_store)
    lineage_repo = LineageRepositoryImpl(state_store)
    classification_repo = ClassificationRepositoryImpl(state_store)
    quality_repo = QualityMetricRepositoryImpl(state_store)

    # Create validator
    validator = DataGovernanceValidator()

    # Create audit logger (mock)
    class MockAuditLogger:
        def log_success(self, action, entity_id, details):
            pass
        def log_failure(self, action, entity_id, errors):
            pass

    audit_logger = MockAuditLogger()

    # Create service
    service = DataGovernanceService(
        asset_repo=asset_repo,
        lineage_repo=lineage_repo,
        classification_repo=classification_repo,
        quality_repo=quality_repo,
        validator=validator,
        audit_logger=audit_logger,
    )

    # Create use cases
    register_asset_uc = RegisterAssetUseCase(service)
    track_lineage_uc = TrackLineageUseCase(service)
    record_quality_uc = RecordQualityMetricUseCase(service)
    list_assets_uc = ListAssetsUseCase(service)
    get_quality_uc = GetAssetQualityUseCase(service)

    return {
        'service': service,
        'asset_repo': asset_repo,
        'lineage_repo': lineage_repo,
        'classification_repo': classification_repo,
        'quality_repo': quality_repo,
        'register_asset_uc': register_asset_uc,
        'track_lineage_uc': track_lineage_uc,
        'record_quality_uc': record_quality_uc,
        'list_assets_uc': list_assets_uc,
        'get_quality_uc': get_quality_uc,
    }


# Initialize services
services = initialize_services()

# ============================================================================
# TABS
# ============================================================================

tab_asset_catalog, tab_lineage, tab_quality, tab_sensitivity = st.tabs([
    "📚 Asset Catalog",
    "🔗 Lineage",
    "📈 Quality Metrics",
    "🔒 Sensitivity Assessment",
])

# ============================================================================
# TAB 1: ASSET CATALOG
# ============================================================================

with tab_asset_catalog:
    st.subheader("Asset Catalog Management")

    col_form, col_list = st.columns([1, 2])

    with col_form:
        st.markdown("### Register New Asset")

        form = AssetRegistrationForm()
        form_data = form.render()

        if form_data:
            request = RegisterAssetRequest(
                asset_name=form_data['asset_name'],
                asset_type=form_data['asset_type'],
                classification=form_data['classification'],
                owner=form_data['owner'],
                description=form_data['description'],
                tags=form_data['tags'],
                steward_email=form_data['steward_email'],
            )

            response = services['register_asset_uc'].execute(request)

            if response.success:
                st.success(f"✅ Asset registered: {response.asset.asset_name}")
                st.rerun()
            else:
                st.error(f"❌ Registration failed: {response.error_message}")

    with col_list:
        st.markdown("### Registered Assets")

        assets = services['list_assets_uc'].execute()

        if assets:
            table = AssetCatalogTable(assets)
            table.render()

            # Statistics
            st.markdown("---")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Assets", len(assets))

            with col2:
                sensitive = len([a for a in assets if a.classification in {"CONFIDENTIAL", "RESTRICTED"}])
                st.metric("Sensitive Assets", sensitive)

            with col3:
                public = len([a for a in assets if a.classification == "PUBLIC"])
                st.metric("Public Assets", public)

            with col4:
                with_steward = len([a for a in assets if a.steward_email])
                st.metric("With Steward", with_steward)
        else:
            st.info("No assets registered yet. Register your first asset above.")

# ============================================================================
# TAB 2: DATA LINEAGE
# ============================================================================

with tab_lineage:
    st.subheader("Data Lineage Tracking")

    col_form, col_viz = st.columns([1, 2])

    with col_form:
        st.markdown("### Track Lineage")

        assets = services['list_assets_uc'].execute()
        asset_names = [a.asset_name for a in assets]

        if asset_names:
            form = LineageTrackingForm(asset_names)
            form_data = form.render()

            if form_data:
                # Map asset name to ID
                asset_map = {a.asset_name: a.asset_id for a in assets}

                source_id = asset_map.get(form_data['source_asset_id'])
                target_id = asset_map.get(form_data['target_asset_id'])

                if source_id and target_id:
                    request = TrackLineageRequest(
                        source_asset_id=source_id,
                        target_asset_id=target_id,
                        relationship_type=form_data['relationship_type'],
                        description=form_data['description'],
                    )

                    response = services['track_lineage_uc'].execute(request)

                    if response.success:
                        st.success(f"✅ Lineage tracked: {form_data['source_asset_id']} → {form_data['target_asset_id']}")
                        st.rerun()
                    else:
                        st.error(f"❌ Tracking failed: {response.error_message}")
        else:
            st.info("Register assets first to track lineage.")

    with col_viz:
        st.markdown("### Lineage Relationships")

        lineages = services['lineage_repo'].find_all()

        if lineages:
            # Create asset dict for lookups
            assets = services['list_assets_uc'].execute()
            assets_dict = {a.asset_id: {"asset_name": a.asset_name} for a in assets}

            table = LineageVisualizationTable(lineages, assets_dict)
            table.render()

            # Statistics
            st.markdown("---")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Relationships", len(lineages))

            with col2:
                dependencies = len([l for l in lineages if l.relationship_type == "DEPENDS_ON"])
                st.metric("Dependencies", dependencies)

            with col3:
                derived = len([l for l in lineages if l.relationship_type == "DERIVED_FROM"])
                st.metric("Derived Assets", derived)
        else:
            st.info("No lineage relationships tracked yet.")

# ============================================================================
# TAB 3: QUALITY METRICS
# ============================================================================

with tab_quality:
    st.subheader("Data Quality Metrics")

    col_form, col_metrics = st.columns([1, 2])

    with col_form:
        st.markdown("### Record Metric")

        assets = services['list_assets_uc'].execute()
        asset_names = [a.asset_name for a in assets]

        if asset_names:
            form = QualityMetricForm(asset_names)
            form_data = form.render()

            if form_data:
                # Map asset name to ID
                asset_map = {a.asset_name: a.asset_id for a in assets}
                asset_id = asset_map.get(form_data['asset_id'])

                if asset_id:
                    request = RecordQualityMetricRequest(
                        asset_id=asset_id,
                        metric_name=form_data['metric_name'],
                        status=form_data['status'],
                        score=form_data['score'],
                        description=form_data['description'],
                    )

                    response = services['record_quality_uc'].execute(request)

                    if response.success:
                        st.success(f"✅ Quality metric recorded for {form_data['asset_id']}")
                        st.rerun()
                    else:
                        st.error(f"❌ Recording failed: {response.error_message}")
        else:
            st.info("Register assets first to record metrics.")

    with col_metrics:
        st.markdown("### Quality Dashboard")

        metrics = services['quality_repo'].find_all()

        if metrics:
            # Create asset dict for lookups
            assets = services['list_assets_uc'].execute()
            assets_dict = {a.asset_id: {"asset_name": a.asset_name} for a in assets}

            table = QualityMetricsTable(metrics, assets_dict)
            table.render()

            # Quality trends
            st.markdown("---")
            st.markdown("#### Quality Distribution")

            quality_counts = {
                "EXCELLENT": len([m for m in metrics if m.status == "EXCELLENT"]),
                "GOOD": len([m for m in metrics if m.status == "GOOD"]),
                "FAIR": len([m for m in metrics if m.status == "FAIR"]),
                "POOR": len([m for m in metrics if m.status == "POOR"]),
            }

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("🟢 Excellent", quality_counts["EXCELLENT"])

            with col2:
                st.metric("🟡 Good", quality_counts["GOOD"])

            with col3:
                st.metric("🟠 Fair", quality_counts["FAIR"])

            with col4:
                st.metric("🔴 Poor", quality_counts["POOR"])
        else:
            st.info("No quality metrics recorded yet.")

# ============================================================================
# TAB 4: SENSITIVITY ASSESSMENT
# ============================================================================

with tab_sensitivity:
    st.subheader("Data Sensitivity & Compliance Assessment")

    st.markdown("""
    This view helps you assess data sensitivity and ensure compliance with data governance policies.
    Sensitive data (Confidential/Restricted) requires a designated Data Steward.
    """)

    assets = services['list_assets_uc'].execute()

    if assets:
        table = SensitivityAssessmentTable(assets)
        table.render()

        # Compliance summary
        st.markdown("---")
        st.markdown("#### Compliance Summary")

        sensitive_assets = [a for a in assets if a.classification in {"CONFIDENTIAL", "RESTRICTED"}]
        compliant_sensitive = [a for a in sensitive_assets if a.steward_email]
        non_compliant = [a for a in sensitive_assets if not a.steward_email]

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Sensitive Assets", len(sensitive_assets))

        with col2:
            compliance_rate = (len(compliant_sensitive) / len(sensitive_assets) * 100) if sensitive_assets else 100
            st.metric("Compliance Rate", f"{compliance_rate:.1f}%")

        with col3:
            st.metric("✅ Compliant", len(compliant_sensitive))

        with col4:
            st.metric("❌ Non-Compliant", len(non_compliant))

        if non_compliant:
            st.warning(f"⚠️ {len(non_compliant)} sensitive asset(s) missing Data Steward assignment!")

            with st.expander("View Non-Compliant Assets"):
                for asset in non_compliant:
                    st.write(f"- **{asset.asset_name}** ({asset.classification}) - Owner: {asset.owner}")
    else:
        st.info("No assets to assess. Register assets first.")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
**Data Governance v2 - Built with SOLID Architecture**

Features:
- 📚 **Asset Catalog**: Register and manage data assets with classification
- 🔗 **Lineage Tracking**: Visualize data flow and dependencies
- 📈 **Quality Metrics**: Monitor data quality over time
- 🔒 **Sensitivity Assessment**: Ensure compliance with governance policies

For issues or suggestions, contact the Data Governance team.
""")
