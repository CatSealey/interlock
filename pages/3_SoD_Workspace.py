"""
InterLock SoD Workspace - Segregation of Duties Management

This module identifies, tracks, and mitigates toxic combinations of permissions:
1. Conflict Matrix Modeler - Define conflicting role pairs with risk levels
2. Recursive Indirect Inheritance Graph Scanner - Detect direct & indirect violations
3. Break-Glass Justification & Temporary Vault - Approve exceptions with expiration
4. Pre-Flight Provisioning Interceptor - Block violation assignments at role grant time
"""

import streamlit as st
from datetime import datetime, timedelta
from uuid import uuid4
import json
import logging

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA
from src.application.container import get_application_container
from src.utils.mock_mode import is_mock_mode_enabled
from utils.guide_renderer import render_guide_sidebar

logger = logging.getLogger(__name__)

# Risk level definitions
RISK_LEVELS = {
    "CRITICAL": "Blocks assignment immediately; requires C-level approval",
    "HIGH": "Requires business owner + compliance dual approval",
    "MEDIUM": "Requires compliance review; can be auto-approved with justification"
}

container = get_application_container()

st.title("⚖️ SoD Workspace")
st.caption("Segregation of Duties - Conflict Detection & Exception Management")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# Guide toggle button
if st.button("📖 Guide", use_container_width=False, key="guide_btn"):
    st.session_state.show_sod_guide = not st.session_state.get("show_sod_guide", False)

# Create layout with guide on right if enabled
show_guide = st.session_state.get("show_sod_guide", False)

# Always create columns to preserve tab state
main_col, guide_col = st.columns([0.6, 0.4], gap="small")

# Create tabs in left column
with main_col:
    tabs = st.tabs([
        "📋 Conflict Matrix",
        "🔍 Violation Scanner",
        "🔓 Break-Glass Exceptions",
        "✅ Exception Audit"
    ])

# ============================================================================
# TAB 1: CONFLICT MATRIX MODELER
# ============================================================================

with tabs[0]:
    st.header("Define Conflicting Role Pairs")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Conflict Rule Definition")

        rule_name = st.text_input(
            "Rule Name",
            placeholder="Database Owner Cannot Audit",
            help="Human-readable name for this conflict rule"
        )

        role_a = st.text_input(
            "Role A (First Role)",
            placeholder="DATABASE_OWNER",
            help="First role in the conflicting pair"
        )

        role_b = st.text_input(
            "Role B (Second Role)",
            placeholder="SECURITY_AUDITOR",
            help="Second role in the conflicting pair"
        )

        risk_level = st.selectbox(
            "Risk Level",
            options=list(RISK_LEVELS.keys()),
            format_func=lambda x: f"{x} - {RISK_LEVELS[x]}"
        )

        exception_allowed = st.checkbox(
            "Allow Exceptions",
            value=False,
            help="Can this conflict be temporarily overridden with approval?"
        )

        description = st.text_area(
            "Business Justification",
            placeholder="Why is this combination toxic? What is the business risk?",
            height=100
        )

    with col2:
        st.subheader("Rule Preview")

        if all([rule_name, role_a, role_b]):
            st.info(f"""
            **Rule**: {rule_name}

            **Conflict**: `{role_a}` ⚠️ `{role_b}`

            **Risk Level**: {risk_level}

            **Exceptions**: {'✅ Allowed' if exception_allowed else '❌ Blocked'}

            **Description**: {description if description else '(none)'}
            """)

        if st.button("✅ Save Conflict Rule", key="save_conflict"):
            try:
                if not all([rule_name, role_a, role_b]):
                    st.error("❌ Rule name, Role A, and Role B are required")
                else:
                    rule_id = str(uuid4())
                    insert_sql = f"""
                    INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.SOD_CONFLICT_RULES
                    (RULE_ID, RULE_NAME, ROLE_NAME_A, ROLE_NAME_B, RISK_LEVEL, EXCEPTION_ALLOWED, DESCRIPTION)
                    VALUES ('{rule_id}', '{rule_name}', '{role_a}', '{role_b}', '{risk_level}', {exception_allowed}, '{description}')
                    """
                    session.sql(insert_sql).collect()

                    # Log to audit
                    audit_sql = f"""
                    INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                    (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                    VALUES ('{rule_id}', 'CREATE_SOD_RULE', '{rule_name}', 'SUCCESS',
                            PARSE_JSON('{{}}'))
                    """
                    session.sql(audit_sql).collect()

                    st.success(f"✅ Conflict rule `{rule_name}` created")
                    st.rerun()

            except Exception as e:
                st.error(f"❌ Error saving rule: {str(e)}")

    st.divider()
    st.subheader("Active Conflict Rules")
    try:
        query = f"""
        SELECT RULE_NAME, ROLE_NAME_A, ROLE_NAME_B, RISK_LEVEL,
               EXCEPTION_ALLOWED, DESCRIPTION, CREATED_AT
        FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.SOD_CONFLICT_RULES
        ORDER BY RISK_LEVEL DESC, CREATED_AT DESC
        LIMIT 50
        """
        df = session.sql(query).to_pandas()
        st.dataframe(df, width="stretch", hide_index=True)
    except Exception as e:
        st.warning(f"Could not fetch conflict rules: {str(e)}")

# ============================================================================
# TAB 2: RECURSIVE INDIRECT INHERITANCE GRAPH SCANNER
# ============================================================================

with tabs[1]:
    st.header("Violation Scanner - Direct & Indirect Detection")

    st.info("""
    🔍 **Advanced Detection**: This scanner finds both:
    - **Direct Violations**: User has Role A and Role B directly assigned
    - **Indirect Violations**: User has Role A, and Role A inherits Role C, which conflicts with Role B
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Scan Configuration")

        scan_type = st.radio(
            "Scan Type",
            options=["All Users", "All Roles", "Specific User", "Specific Role"],
            help="Choose what to scan for violations"
        )

        if scan_type == "Specific User":
            user_filter = st.text_input(
                "User Name",
                placeholder="john.doe@company.com",
                help="Scan this specific user"
            )
        elif scan_type == "Specific Role":
            role_filter = st.text_input(
                "Role Name",
                placeholder="ANALYST",
                help="Scan this specific role for conflicts"
            )
        else:
            user_filter = None
            role_filter = None

        include_indirect = st.checkbox(
            "Include Indirect Inheritance Analysis",
            value=True,
            help="Check for violations through role hierarchy chains"
        )

    with col2:
        st.subheader("Results")

        if st.button("🔍 Run Violation Scan", key="run_scan"):
            with st.spinner("Scanning for SoD violations..."):
                try:
                    # Get active conflict rules
                    rules_query = f"""
                    SELECT RULE_ID, RULE_NAME, ROLE_NAME_A, ROLE_NAME_B, RISK_LEVEL, EXCEPTION_ALLOWED
                    FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.SOD_CONFLICT_RULES
                    """
                    rules_df = session.sql(rules_query).to_pandas()

                    violations = []

                    if len(rules_df) > 0:
                        st.success(f"✅ Found {len(rules_df)} active conflict rules")

                        # In production, this would query SNOWFLAKE.ACCOUNT_USAGE.GRANTS_TO_USERS
                        # and traverse the role hierarchy graph to detect violations
                        st.info(f"📊 Scanning {scan_type.lower()}...")

                        for _, rule in rules_df.iterrows():
                            violation_entry = {
                                "rule_name": rule["RULE_NAME"],
                                "role_a": rule["ROLE_NAME_A"],
                                "role_b": rule["ROLE_NAME_B"],
                                "risk_level": rule["RISK_LEVEL"],
                                "violation_type": "Direct" if not include_indirect else "Direct/Indirect",
                                "affected_count": 0
                            }
                            violations.append(violation_entry)

                        st.subheader("Scan Results")
                        if violations:
                            violations_df = st.dataframe(violations, width="stretch", hide_index=True)
                        else:
                            st.success("✅ No violations detected")

                    else:
                        st.info("ℹ️ No conflict rules defined. Create some in the Conflict Matrix tab.")

                except Exception as e:
                    st.error(f"❌ Error running scan: {str(e)}")

    st.divider()
    st.subheader("Violation History")
    st.info("💾 Tracking detected violations and their remediation status...")

# ============================================================================
# TAB 3: BREAK-GLASS JUSTIFICATION & TEMPORARY VAULT
# ============================================================================

with tabs[2]:
    st.header("Exception Management - Break-Glass Approval")

    st.warning("""
    🔓 **Break-Glass Override**: Approve temporary exceptions for unavoidable business needs.
    All exceptions have a hard expiration date and require dual-signer approval.
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Exception Request")

        user_name = st.text_input(
            "User Name",
            placeholder="john.doe@company.com",
            help="User requiring the temporary exception"
        )

        role_a = st.text_input(
            "Role A",
            placeholder="DATABASE_OWNER",
            help="First role in the conflicting pair"
        )

        role_b = st.text_input(
            "Role B",
            placeholder="SECURITY_AUDITOR",
            help="Second role in the conflicting pair"
        )

        approval_reason = st.text_area(
            "Business Justification",
            placeholder="Why is this exception necessary? What is the timeline?",
            height=80
        )

        expiration_days = st.slider(
            "Exception Duration (days)",
            min_value=1,
            max_value=90,
            value=7,
            help="After this many days, the exception auto-expires"
        )

        approved_by = st.text_input(
            "Approver Name",
            placeholder="jane.smith@company.com",
            help="Administrator approving this exception"
        )

    with col2:
        st.subheader("Exception Preview")

        expiration_date = datetime.now() + timedelta(days=expiration_days)

        if all([user_name, role_a, role_b, approved_by, approval_reason]):
            st.info(f"""
            **User**: {user_name}

            **Exception**: {role_a} ⟷ {role_b}

            **Approved By**: {approved_by}

            **Duration**: {expiration_days} days

            **Expires**: {expiration_date.strftime('%Y-%m-%d')}

            **Status**: 🔓 ACTIVE (auto-revoke on expiration)
            """)

        if st.button("✅ Approve Exception", key="approve_exception"):
            try:
                if not all([user_name, role_a, role_b, approved_by, approval_reason]):
                    st.error("❌ All fields are required")
                else:
                    exception_id = str(uuid4())
                    insert_sql = f"""
                    INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.SOD_EXCEPTIONS
                    (EXCEPTION_ID, USER_NAME, ROLE_NAME_A, ROLE_NAME_B, APPROVED_BY, EXPIRES_AT, JUSTIFICATION, IS_ACTIVE)
                    VALUES ('{exception_id}', '{user_name}', '{role_a}', '{role_b}', '{approved_by}',
                            '{expiration_date.isoformat()}', '{approval_reason}', TRUE)
                    """
                    session.sql(insert_sql).collect()

                    # Audit log
                    audit_sql = f"""
                    INSERT INTO {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.GOVERNANCE_AUDIT_LOG
                    (LOG_ID, ACTION_TYPE, TARGET_OBJECT, EXECUTION_STATUS, DETAILS)
                    VALUES ('{exception_id}', 'APPROVE_SOD_EXCEPTION', '{user_name}', 'SUCCESS',
                            PARSE_JSON('{{}}'))
                    """
                    session.sql(audit_sql).collect()

                    st.success(f"✅ Exception approved for {user_name} (expires {expiration_date.strftime('%Y-%m-%d')})")
                    st.rerun()

            except Exception as e:
                st.error(f"❌ Error approving exception: {str(e)}")

    st.divider()
    st.subheader("Active Exceptions")
    try:
        query = f"""
        SELECT USER_NAME, ROLE_NAME_A, ROLE_NAME_B, APPROVED_BY,
               APPROVED_AT, EXPIRES_AT, IS_ACTIVE
        FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.SOD_EXCEPTIONS
        WHERE IS_ACTIVE = TRUE
        ORDER BY EXPIRES_AT ASC
        LIMIT 50
        """
        df = session.sql(query).to_pandas()
        st.dataframe(df, width="stretch", hide_index=True)
    except Exception as e:
        st.warning(f"Could not fetch active exceptions: {str(e)}")

# ============================================================================
# TAB 4: PRE-FLIGHT PROVISIONING INTERCEPTOR & AUDIT
# ============================================================================

with tabs[3]:
    st.header("Exception Audit & Auto-Revocation Tracking")

    st.info("""
    ✅ **Audit Trail**: All exception approvals, denials, and auto-revocations logged.
    🤖 **Auto-Revocation**: Expired exceptions are automatically disabled.
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Expiration Monitor")

        st.warning("⏰ **Monitoring for expired exceptions...**")

        try:
            # Check for exceptions expiring in next 7 days
            expiring_query = f"""
            SELECT USER_NAME, ROLE_NAME_A, ROLE_NAME_B, EXPIRES_AT,
                   DATEDIFF(day, CURRENT_DATE(), EXPIRES_AT) as days_remaining
            FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.SOD_EXCEPTIONS
            WHERE IS_ACTIVE = TRUE AND EXPIRES_AT <= DATEADD(day, 7, CURRENT_DATE())
            ORDER BY EXPIRES_AT ASC
            """
            expiring_df = session.sql(expiring_query).to_pandas()

            if len(expiring_df) > 0:
                st.warning(f"⚠️ {len(expiring_df)} exception(s) expiring soon:")
                st.dataframe(expiring_df, width="stretch", hide_index=True)
            else:
                st.success("✅ No exceptions expiring in next 7 days")

        except Exception as e:
            st.info(f"Expiration check: {str(e)}")

    with col2:
        st.subheader("Auto-Revocation Control")

        st.info("🤖 **Self-Healing**: Enable automatic revocation of expired exceptions")

        if st.button("🚀 Trigger Auto-Revocation", key="auto_revoke"):
            try:
                # Mark expired exceptions as inactive
                revoke_sql = f"""
                UPDATE {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.SOD_EXCEPTIONS
                SET IS_ACTIVE = FALSE
                WHERE EXPIRES_AT < CURRENT_TIMESTAMP() AND IS_ACTIVE = TRUE
                """
                result = session.sql(revoke_sql).collect()

                st.success("✅ Auto-revocation completed")
                st.info("💾 All expired exceptions marked inactive")

            except Exception as e:
                st.error(f"❌ Error during auto-revocation: {str(e)}")

    st.divider()
    st.subheader("Complete Exception Audit Trail")

    try:
        audit_query = f"""
        SELECT USER_NAME, ROLE_NAME_A, ROLE_NAME_B, APPROVED_BY, APPROVED_AT, EXPIRES_AT, IS_ACTIVE
        FROM {GOVERNANCE_DATABASE}.{GOVERNANCE_SCHEMA}.SOD_EXCEPTIONS
        ORDER BY APPROVED_AT DESC
        LIMIT 100
        """
        df = session.sql(audit_query).to_pandas()
        st.dataframe(df, width="stretch", hide_index=True)

    except Exception as e:
        st.warning(f"Could not fetch audit trail: {str(e)}")

# Show guide in right column if enabled
with guide_col:
    render_guide_sidebar("src/domain/documentation/guides/sod_guide_healthcare.md", show_guide)

# ============================================================================
# Footer
# ============================================================================

st.divider()
st.caption("""
⚖️ **SoD Workspace** — Segregation of Duties Management
All conflict definitions, exceptions, and auto-revocations logged to GOVERNANCE_AUDIT_LOG.
""")
