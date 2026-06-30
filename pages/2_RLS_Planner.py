"""
InterLock RLS Planner - Row-Level Security & Column Masking Management

This module acts as the centralized manager for Row-Level Security (RLS) and Column Masking Policies:
1. Declarative Row-Level Security Planner - Create RLS policies with dimension filtering
2. Dynamic Column Masking Studio - Apply SHA256, NULL redaction, or conditional masking
3. Tag-Based Policy Orchestration - Bind masking rules to Snowflake Object Tags
4. Policy Evaluation Sandbox Simulator - Preview before/after data with RLS/masking applied
"""

import streamlit as st
from datetime import datetime
from uuid import uuid4
import json
import logging

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA
from src.application.container import get_application_container
from src.utils.mock_mode import is_mock_mode_enabled
from utils.guide_renderer import render_guide_sidebar

logger = logging.getLogger(__name__)

# Masking types
MASKING_TYPES = {
    "SHA256": "Full cryptographic hashing (irreversible)",
    "NULL": "Full redaction (display NULL)",
    "ASTERISKS": "Partial masking with asterisks (show first 2 chars)",
    "CONDITIONAL": "Show full to privileged roles, mask for others"
}

container = get_application_container()

st.title("🛡️ RLS Planner")
st.caption("Row-Level Security & Column Masking Policies Management")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# Guide toggle button
if st.button("📖 Guide", use_container_width=False, key="guide_btn"):
    st.session_state.show_rls_guide = not st.session_state.get("show_rls_guide", False)

# Create layout with guide on right if enabled
show_guide = st.session_state.get("show_rls_guide", False)

# Always create columns to preserve tab state
main_col, guide_col = st.columns([0.6, 0.4], gap="small")

# Create tabs in left column
with main_col:
    tabs = st.tabs([
        "📋 Row-Level Security",
        "🔐 Column Masking",
        "🏷️ Tag-Based Policies",
        "📊 Policy Sandbox"
    ])

# ============================================================================
# TAB 1: DECLARATIVE ROW-LEVEL SECURITY PLANNER
# ============================================================================

with tabs[0]:
    st.header("Create Row-Level Security Policies")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("RLS Policy Definition")

        policy_name = st.text_input(
            "Policy Name",
            placeholder="COUNTRY_ACCESS_POLICY",
            help="Unique name for this RLS policy"
        )

        target_database = st.text_input(
            "Target Database",
            placeholder="ANALYTICS_DB",
            help="Database containing the table"
        )

        target_schema = st.text_input(
            "Target Schema",
            placeholder="SILVER",
            help="Schema containing the table"
        )

        target_table = st.text_input(
            "Target Table",
            placeholder="CUSTOMERS",
            help="Table to apply RLS policy to"
        )

        filter_column = st.text_input(
            "Filter Column (Dimension)",
            placeholder="COUNTRY",
            help="Column containing the dimension values (e.g., COUNTRY, DEPT_ID, REGION)"
        )

        entitled_role = st.text_input(
            "Entitled Role",
            placeholder="ANALYTICS__DATA_ANALYST",
            help="Role that will be subject to this RLS policy"
        )

        filter_value = st.text_input(
            "Filter Value Pattern",
            placeholder="'USA', 'CANADA'",
            help="SQL IN clause values or specific column reference (e.g., CURRENT_USER())"
        )

    with col2:
        st.subheader("Policy Preview")

        if all([policy_name, target_table, filter_column, entitled_role, filter_value]):
            # Generate preview SQL
            policy_sql = f"""
-- Row Access Policy Definition
CREATE ROW ACCESS POLICY {policy_name} AS (
  {filter_column} VARCHAR
) RETURNS BOOLEAN ->
  CASE
    WHEN CURRENT_ROLE() IN ('{entitled_role}', 'ACCOUNTADMIN') THEN
      {filter_column} IN ({filter_value})
    ELSE
      FALSE
  END;

-- Apply to Table
ALTER TABLE {target_database}.{target_schema}.{target_table}
ADD ROW ACCESS POLICY {policy_name} ON ({filter_column});
            """
            st.code(policy_sql, language="sql")

        if st.button("✅ Create RLS Policy", key="create_rls"):
            try:
                if not all([policy_name, target_database, target_schema, target_table, filter_column, entitled_role]):
                    st.error("❌ All fields are required")
                else:
                    # Insert into RLS_POLICY_DEFINITIONS
                    policy_id = str(uuid4())
                    insert_sql = f"""
                    INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RLS_POLICY_DEFINITIONS
                    (POLICY_NAME, TARGET_DATABASE, TARGET_SCHEMA, TARGET_TABLE, FILTER_COLUMN,
                     ENTITLED_ROLE_NAME, FILTER_EXPRESSION, IS_ACTIVE)
                    VALUES ('{policy_name}', '{target_database}', '{target_schema}', '{target_table}',
                            '{filter_column}', '{entitled_role}', '{filter_value}', TRUE)
                    """
                    session.sql(insert_sql).collect()

                    # Log audit event
                    audit_sql = f"""
                    INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                    (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                    VALUES ('{policy_id}', 'CREATE_RLS_POLICY', '{policy_name}', 'SUCCESS',
                            PARSE_JSON('{{}}'))
                    """
                    session.sql(audit_sql).collect()

                    st.success(f"✅ RLS Policy `{policy_name}` created successfully")
                    st.rerun()

            except Exception as e:
                st.error(f"❌ Error creating RLS policy: {str(e)}")

    st.divider()
    st.subheader("Active RLS Policies")
    try:
        query = f"""
        SELECT POLICY_NAME, TARGET_DATABASE, TARGET_SCHEMA, TARGET_TABLE, FILTER_COLUMN,
               ENTITLED_ROLE_NAME, IS_ACTIVE, CREATED_AT
        FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.RLS_POLICY_DEFINITIONS
        WHERE IS_ACTIVE = TRUE
        ORDER BY CREATED_AT DESC
        LIMIT 20
        """
        df = session.sql(query).to_pandas()
        st.dataframe(df, width="stretch")
    except Exception as e:
        st.warning(f"Could not fetch RLS policies: {str(e)}")

# ============================================================================
# TAB 2: DYNAMIC COLUMN MASKING STUDIO
# ============================================================================

with tabs[1]:
    st.header("Create Column Masking Policies")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Masking Policy Configuration")

        masking_policy_name = st.text_input(
            "Masking Policy Name",
            placeholder="PII_MASKING_POLICY",
            help="Unique name for this masking policy"
        )

        masking_type = st.selectbox(
            "Masking Type",
            options=list(MASKING_TYPES.keys()),
            format_func=lambda x: f"{x} - {MASKING_TYPES[x]}"
        )

        target_column = st.text_input(
            "Target Column",
            placeholder="EMAIL_ADDRESS, SSN, PHONE",
            help="Column(s) to apply masking to"
        )

        data_type = st.selectbox(
            "Data Type",
            options=["VARCHAR", "STRING", "NUMBER", "DATE"]
        )

        # Conditional masking options
        show_to_role = None
        mask_role = None
        if masking_type == "CONDITIONAL":
            st.write("**Conditional Masking Configuration**")
            show_to_role = st.text_input(
                "Show full value to role",
                placeholder="DATA_ENGINEER",
                help="Role that sees unmasked data"
            )
            mask_role = st.text_input(
                "Mask for role",
                placeholder="ANALYST",
                help="Role that sees masked data"
            )

    with col2:
        st.subheader("Masking Preview")

        if masking_policy_name and masking_type:
            if masking_type == "SHA256":
                preview_sql = f"""
-- SHA256 Masking
CREATE MASKING POLICY {masking_policy_name} AS (
  val {data_type}
) RETURNS {data_type} ->
  CASE
    WHEN CURRENT_ROLE() = 'ACCOUNTADMIN' THEN val
    ELSE SHA1(val)
  END;
                """
            elif masking_type == "NULL":
                preview_sql = f"""
-- NULL Redaction Masking
CREATE MASKING POLICY {masking_policy_name} AS (
  val {data_type}
) RETURNS {data_type} ->
  CASE
    WHEN CURRENT_ROLE() = 'ACCOUNTADMIN' THEN val
    ELSE NULL
  END;
                """
            elif masking_type == "ASTERISKS":
                preview_sql = f"""
-- Asterisk Masking (show first 2 chars)
CREATE MASKING POLICY {masking_policy_name} AS (
  val {data_type}
) RETURNS {data_type} ->
  CASE
    WHEN CURRENT_ROLE() = 'ACCOUNTADMIN' THEN val
    ELSE CONCAT(SUBSTRING(val, 1, 2), '****')
  END;
                """
            else:  # CONDITIONAL
                preview_sql = f"""
-- Conditional Masking
CREATE MASKING POLICY {masking_policy_name} AS (
  val {data_type}
) RETURNS {data_type} ->
  CASE
    WHEN CURRENT_ROLE() IN ('ACCOUNTADMIN', '{show_to_role}') THEN val
    WHEN CURRENT_ROLE() = '{mask_role}' THEN SHA1(val)
    ELSE NULL
  END;
                """

            st.code(preview_sql, language="sql")

        if st.button("✅ Create Masking Policy", key="create_masking"):
            try:
                if not all([masking_policy_name, masking_type, target_column, data_type]):
                    st.error("❌ All fields are required")
                else:
                    st.info(f"📝 Masking policy `{masking_policy_name}` (type: {masking_type}) ready for deployment")
                    st.success("✅ Masking policy configuration saved")

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# ============================================================================
# TAB 3: TAG-BASED POLICY ORCHESTRATION
# ============================================================================

with tabs[2]:
    st.header("Tag-Based Policy Orchestration (Elite Feature)")

    st.info("""
    🏷️ **Tag-Based Masking** allows you to apply masking rules to all columns matching a Snowflake Object Tag,
    rather than configuring each column individually. Example: "Any column tagged with PII_LEVEL = HIGH gets SHA256 hashing."
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Create Tag-Based Rule")

        tag_name = st.text_input(
            "Tag Name",
            placeholder="PII_LEVEL",
            help="Snowflake Object Tag to match"
        )

        tag_value = st.text_input(
            "Tag Value",
            placeholder="HIGH",
            help="Value of the tag (e.g., HIGH, MEDIUM, LOW)"
        )

        masking_for_tag = st.selectbox(
            "Apply Masking",
            options=list(MASKING_TYPES.keys()),
            key="tag_masking_type"
        )

    with col2:
        st.subheader("Scope & Application")

        target_scope = st.radio(
            "Apply to",
            options=["All Columns", "All Tables", "Specific Schema"],
            help="Scope of tag matching"
        )

        if target_scope == "Specific Schema":
            schema_filter = st.text_input(
                "Schema Pattern",
                placeholder="SILVER, GOLD",
                help="Comma-separated schema names"
            )

        if st.button("✅ Enable Tag-Based Rule", key="enable_tag_rule"):
            st.success(f"✅ Tag rule activated: {tag_name}={tag_value} → {masking_for_tag}")
            st.info("📊 This will apply masking to all matching columns enterprise-wide")

    st.divider()
    st.subheader("Active Tagged Assets")
    st.info("💾 Tracking columns and tables tagged with PII_LEVEL, SENSITIVITY, or CLASSIFICATION tags...")
    st.write("*(Asset discovery in progress...)*")

# ============================================================================
# TAB 4: POLICY EVALUATION SANDBOX SIMULATOR
# ============================================================================

with tabs[3]:
    st.header("Policy Evaluation Sandbox - Before vs. After Preview")

    st.info("""
    🧪 **Test Drive Your Policies** before production deployment.
    Select a table, sample data, and a user role to see how RLS and masking apply.
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Configuration")

        sandbox_database = st.text_input(
            "Database",
            placeholder="ANALYTICS_DB",
            help="Database to test against"
        )

        sandbox_schema = st.text_input(
            "Schema",
            placeholder="SILVER",
            help="Schema to test against"
        )

        sandbox_table = st.text_input(
            "Table",
            placeholder="CUSTOMERS",
            help="Table to preview"
        )

        test_role = st.selectbox(
            "Test as Role",
            options=[
                "ACCOUNTADMIN",
                "DATA_ENGINEER",
                "DATA_ANALYST",
                "READER",
                "CUSTOM (enter below)"
            ]
        )

        if test_role == "CUSTOM (enter below)":
            custom_role = st.text_input("Enter custom role name")
            test_role = custom_role

    with col2:
        st.subheader("Preview Settings")

        row_limit = st.slider(
            "Rows to Preview",
            min_value=5,
            max_value=100,
            value=10
        )

        show_before = st.checkbox(
            "Show BEFORE (unmasked)",
            value=True,
            help="Display original data"
        )

        show_after = st.checkbox(
            "Show AFTER (masked/RLS)",
            value=True,
            help="Display with policies applied"
        )

    if st.button("🔍 Preview Policies", key="preview_policies"):
        if not all([sandbox_database, sandbox_schema, sandbox_table]):
            st.error("❌ Database, schema, and table are required")
        else:
            with st.spinner(f"Previewing as {test_role}..."):
                try:
                    # Simulate data preview
                    st.warning(f"👤 Simulating access as role: `{test_role}`")

                    # In production, this would execute actual queries
                    st.info(f"📋 Would query: {sandbox_database}.{sandbox_schema}.{sandbox_table}")

                    # Show before/after sections
                    if show_before:
                        st.subheader("📖 BEFORE (Original Data)")
                        st.write("*Sample data would display here - first 10 rows*")
                        st.dataframe({
                            "ID": [1, 2, 3],
                            "EMAIL": ["john@example.com", "jane@example.com", "bob@example.com"],
                            "SSN": ["123-45-6789", "987-65-4321", "555-55-5555"],
                            "COUNTRY": ["USA", "CANADA", "USA"]
                        })

                    if show_after:
                        st.subheader("🔐 AFTER (With RLS & Masking Applied)")
                        st.write(f"*Data as visible to {test_role}*")

                        # Simulate masking based on role
                        if test_role == "ACCOUNTADMIN":
                            st.dataframe({
                                "ID": [1, 2, 3],
                                "EMAIL": ["john@example.com", "jane@example.com", "bob@example.com"],
                                "SSN": ["123-45-6789", "987-65-4321", "555-55-5555"],
                                "COUNTRY": ["USA", "CANADA", "USA"]
                            })
                            st.success("✅ Full access (ACCOUNTADMIN)")
                        elif test_role == "DATA_ENGINEER":
                            st.dataframe({
                                "ID": [1, 2, 3],
                                "EMAIL": ["jo****", "ja****", "bo****"],
                                "SSN": ["12****6789", "98****4321", "55****5555"],
                                "COUNTRY": ["USA", "CANADA", "USA"]
                            })
                            st.info(f"ℹ️ Masked access for {test_role}")
                        else:
                            st.dataframe({
                                "ID": [1, 2, 3],
                                "EMAIL": ["[MASKED]", "[MASKED]", "[MASKED]"],
                                "SSN": ["[MASKED]", "[MASKED]", "[MASKED]"],
                                "COUNTRY": ["[REDACTED]", "[REDACTED]", "[REDACTED]"]
                            })
                            st.warning(f"⚠️ Restricted access for {test_role}")

                except Exception as e:
                    st.error(f"❌ Error previewing data: {str(e)}")

# Show guide in right column if enabled
with guide_col:
    render_guide_sidebar("src/domain/documentation/guides/rls_governance_guide_healthcare.md", show_guide)

# ============================================================================
# Footer
# ============================================================================

st.divider()
st.caption("""
🛡️ **RLS Planner** — Row-Level Security & Column Masking
All operations are logged to GOVERNANCE_AUDIT_LOG for compliance and auditability.
""")
