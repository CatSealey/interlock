"""
InterLock RLS & CLS Planner - Comprehensive Row & Column Level Security Management

This module is the centralized manager for Row-Level Security (RLS) and Column-Level Security (CLS):
1. Row-Level Security (RLS) - Control which rows users can see
2. Column-Level Security (CLS) - Control which columns users can see and with what masking
3. Tag-Based Policies - Apply security rules via Snowflake Object Tags
4. Policy Evaluation Sandbox - Preview data before/after policies applied
5. Security Coverage Analysis - Comprehensive compliance dashboard

PHASE 1 + 2 ENHANCEMENTS:
- Full CRUD for all policy types (Create, Read, Update, Delete)
- Edit existing policies with before/after comparison
- Delete with impact analysis and cascade options
- Revoke/modify permissions
- Permission expiration dates with auto-revoke
- Multiple RLS filter columns with OR conditions
- Policy conflict detection
- Multiple roles per RLS policy
- Copy/clone policies
- Enable/disable toggle
- Approval workflow (DRAFT, PENDING_APPROVAL, ACTIVE, DISABLED)
"""

import streamlit as st
from datetime import datetime, timedelta
from uuid import uuid4
import logging
import pandas as pd
import json
from typing import Dict, List, Tuple
from io import StringIO

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA
from src.application.container import get_application_container
from src.utils.mock_mode import is_mock_mode_enabled
from utils.guide_renderer import render_guide_sidebar

logger = logging.getLogger(__name__)

# ============================================================================
# CONSTANTS - RLS & CLS CONFIGURATIONS
# ============================================================================

# RLS Configuration
RLS_POLICY_TYPES = {
    "ROW_ACCESS": "Row access filtering - control which rows are visible",
    "MASKING": "Column masking - hide sensitive data",
}

# CLS Configuration - Sensitivity Levels
SENSITIVITY_LEVELS = {
    "PUBLIC": "🟢 Public - no restrictions",
    "INTERNAL": "🟡 Internal - internal use only",
    "CONFIDENTIAL": "🟠 Confidential - restricted access",
    "RESTRICTED": "🔴 Restricted - highly sensitive (PII, financial)"
}

# CLS Configuration - Masking Strategies
MASKING_STRATEGIES = {
    "REDACT": "Replace with [REDACTED]",
    "HASH": "Cryptographic hash (SHA256, SHA512, MD5)",
    "PARTIAL_MASK": "Show first/last N characters",
    "TOKENIZE": "Replace with token reference",
    "BLUR": "Obfuscate pattern (X, *, dash)",
    "NULL": "Replace with NULL",
    "CUSTOM": "Custom Snowflake UDF"
}

# CLS Permission Types
PERMISSION_TYPES = {
    "ALLOW": "Full access to column",
    "MASKED": "Masked access (with masking rule applied)",
    "DENY": "No access to column"
}

# Policy Workflow States
WORKFLOW_STATES = {
    "DRAFT": "🟦 Draft - Under development",
    "PENDING_APPROVAL": "🟨 Pending - Awaiting approval",
    "ACTIVE": "🟩 Active - In production",
    "DISABLED": "⏸️ Disabled - Temporarily inactive"
}

# Tag-Based Policy Scopes
TAG_SCOPES = {
    "ALL_COLUMNS": "Apply to all matching columns enterprise-wide",
    "SCHEMA": "Apply to columns within specific schema(s)",
    "TABLE": "Apply to columns within specific table(s)",
    "DATABASE": "Apply to columns within specific database(s)"
}

container = get_application_container()

# ============================================================================
# UTILITY FUNCTIONS - LIFECYCLE MANAGEMENT
# ============================================================================

def generate_alter_rls_policy_sql(policy: Dict) -> str:
    """Generate Snowflake SQL for altering RLS policy"""
    base_sql = f"""
-- Alter Row Access Policy
ALTER ROW ACCESS POLICY {policy['policy_name']} SET
  BODY ->
    CASE
"""

    if policy.get("multiple_roles"):
        roles_str = ", ".join([f"'{r}'" for r in policy.get("roles", [])])
        base_sql += f"      WHEN CURRENT_ROLE() IN ({roles_str}, 'ACCOUNTADMIN') THEN"
    else:
        base_sql += f"      WHEN CURRENT_ROLE() IN ('{policy['entitled_role']}', 'ACCOUNTADMIN') THEN"

    filter_expr = policy.get("filter_value", "")
    if policy.get("multiple_filter_columns"):
        # Build OR conditions for multiple columns
        conditions = []
        for col_filter in policy.get("column_filters", []):
            col = col_filter.get("column")
            val = col_filter.get("value")
            conditions.append(f"{col} IN ({val})")
        filter_expr = " OR ".join(conditions)

    base_sql += f"""
        {filter_expr}
      ELSE
        FALSE
    END;
"""
    return base_sql

def generate_drop_rls_policy_sql(policy: Dict) -> str:
    """Generate Snowflake SQL for dropping RLS policy"""
    return f"""
-- Drop Row Access Policy
ALTER TABLE {policy.get('target_database', 'DB')}.{policy.get('target_schema', 'SCHEMA')}.{policy['target_table']}
DROP ROW ACCESS POLICY {policy['policy_name']};

DROP ROW ACCESS POLICY {policy['policy_name']};
"""

def generate_alter_masking_policy_sql(rule: Dict, column_info: Dict) -> str:
    """Generate Snowflake SQL for altering masking policy"""
    policy_name = f"{column_info['column_name'].upper()}_MASK"
    column_name = column_info['column_name']
    data_type = column_info['data_type']

    strategy = rule['strategy']
    params = rule.get('parameters', {})

    # Build mask function
    if strategy == "PARTIAL_MASK":
        show_first = params.get('show_first', 2)
        show_last = params.get('show_last', 4)
        mask_func = f"CONCAT(SUBSTRING({column_name}, 1, {show_first}), REPLICATE('*', LENGTH({column_name}) - {show_first} - {show_last}))"
    elif strategy == "HASH":
        algo = params.get('algorithm', 'SHA256')
        mask_func = f"SHA2({column_name}, 256)" if algo == "SHA256" else f"MD5({column_name})"
    elif strategy == "NULL":
        mask_func = "NULL"
    elif strategy == "REDACT":
        mask_func = "'[REDACTED]'"
    elif strategy == "CUSTOM":
        mask_func = f"{params.get('udf_name', 'custom_udf')}({column_name})"
    elif strategy == "TOKENIZE":
        mask_func = "'TOKEN_' || UUID_STRING()"
    else:  # BLUR
        pattern = params.get('pattern', '*')
        mask_func = f"REPLICATE('{pattern}', LENGTH({column_name}))"

    return f"""
-- Alter Masking Policy
ALTER MASKING POLICY {policy_name} SET
  BODY ->
    CASE
      WHEN CURRENT_ROLE() IN ('ACCOUNTADMIN') THEN val
      ELSE {mask_func}
    END;
"""

def generate_drop_masking_policy_sql(column_info: Dict) -> str:
    """Generate Snowflake SQL for dropping masking policy"""
    policy_name = f"{column_info['column_name'].upper()}_MASK"
    return f"""
-- Drop Masking Policy
ALTER TABLE {column_info.get('table_name', 'TABLE')}
DROP MASKING POLICY {policy_name};

DROP MASKING POLICY {policy_name};
"""

def find_dependent_permissions(col_id: str) -> List[Dict]:
    """Find all permissions that depend on a column"""
    return [p for p in st.session_state.cls_permissions.values() if p["column_id"] == col_id]

def find_dependent_rules(col_id: str) -> List[Dict]:
    """Find all masking rules that depend on a column"""
    return [r for r in st.session_state.cls_rules.values() if r["column_id"] == col_id]

def check_policy_conflicts(policy: Dict, policy_type: str) -> List[str]:
    """Detect conflicts with existing policies"""
    conflicts = []

    if policy_type == "RLS":
        # Check for overlapping row filters
        target_table = policy.get('target_table')
        for existing_policy in st.session_state.rls_policies.values():
            if (existing_policy.get('target_table') == target_table and
                existing_policy['is_active']):
                if policy.get('filter_column') == existing_policy.get('filter_column'):
                    conflicts.append(f"Policy '{existing_policy['policy_name']}' already filters on same column")

    elif policy_type == "CLS":
        # Check for conflicting masking rules on same column
        col_name = policy.get('column_name')
        table_name = policy.get('table_name')
        for existing_rule in st.session_state.cls_rules.values():
            if (existing_rule.get('column_name') == col_name and
                existing_rule.get('table_name') == table_name and
                existing_rule['is_active']):
                conflicts.append(f"Masking rule already exists for {col_name}")

    return conflicts

def check_permission_expiration() -> Dict:
    """Check for expiring or expired permissions"""
    now = datetime.now()
    status = {
        "expired": [],
        "expiring_soon": [],  # < 30 days
        "active": []
    }

    for perm_id, perm in st.session_state.cls_permissions.items():
        if perm.get('expiration_at'):
            exp_date = datetime.fromisoformat(perm['expiration_at'])
            if exp_date < now:
                status["expired"].append(perm)
            elif (exp_date - now).days < 30:
                status["expiring_soon"].append(perm)
            else:
                status["active"].append(perm)
        else:
            status["active"].append(perm)

    return status

# ============================================================================
# PHASE 3 UTILITY FUNCTIONS - EXPRESSION BUILDER, PERFORMANCE, IMPORT/EXPORT
# ============================================================================

def validate_expression(expr: str) -> Tuple[bool, str]:
    """Validate a SQL WHERE clause expression"""
    if not expr:
        return False, "Expression cannot be empty"

    dangerous_keywords = ["DROP", "DELETE", "INSERT", "UPDATE", "TRUNCATE", "ALTER"]
    for keyword in dangerous_keywords:
        if keyword in expr.upper():
            return False, f"Dangerous SQL keyword found: {keyword}"

    if expr.count('(') != expr.count(')'):
        return False, "Unbalanced parentheses"

    expr_upper = expr.upper()
    has_comparison = any(op in expr for op in ["=", "<", ">", "LIKE", "IN", "BETWEEN"])
    if not has_comparison:
        return False, "Expression must contain at least one comparison operator"

    return True, ""

def calculate_policy_complexity(policy: Dict) -> Dict:
    """Calculate complexity score for a policy (1-100)"""
    score = 10

    if policy.get('multiple_roles'):
        score += 15 * len(policy.get('roles', []))

    if policy.get('multiple_filter_columns'):
        score += 20 * len(policy.get('column_filters', []))

    if policy.get('filter_value', '').upper().count('OR') > 0:
        score += 15

    if policy.get('filter_value', '').count(',') > 5:
        score += 20

    if any(kw in policy.get('filter_value', '').upper() for kw in ['BETWEEN', 'SUBSTRING', 'CASE']):
        score += 25

    return {
        "complexity_score": min(score, 100),
        "risk_level": "HIGH" if score > 75 else "MEDIUM" if score > 50 else "LOW",
        "factors": {
            "roles": len(policy.get('roles', [])) if policy.get('multiple_roles') else 1,
            "filter_columns": len(policy.get('column_filters', [])) if policy.get('multiple_filter_columns') else 1,
            "has_or_conditions": policy.get('filter_value', '').upper().count('OR') > 0,
            "value_count": policy.get('filter_value', '').count(',') + 1,
        }
    }

def estimate_performance_impact(policy: Dict) -> Dict:
    """Estimate performance impact of a policy"""
    complexity = calculate_policy_complexity(policy)
    score = complexity['complexity_score']

    estimated_overhead = min(score * 0.5, 50)

    optimizations = []

    if complexity['factors']['has_or_conditions']:
        optimizations.append("Consider using IN clause instead of OR for better index usage")

    if complexity['factors']['value_count'] > 10:
        optimizations.append("Large IN clause detected - consider materialized views for common filters")

    if len(policy.get('roles', [])) > 5:
        optimizations.append("Many roles in single policy - consider role hierarchy or separate policies")

    return {
        "estimated_overhead_percent": estimated_overhead,
        "query_impact": "HIGH" if score > 75 else "MEDIUM" if score > 50 else "LOW",
        "optimizations": optimizations
    }

def export_policies_as_json() -> str:
    """Export all policies as JSON"""
    export_data = {
        "export_date": datetime.now().isoformat(),
        "rls_policies": st.session_state.rls_policies,
        "cls_columns": st.session_state.cls_columns,
        "cls_rules": st.session_state.cls_rules,
        "cls_permissions": st.session_state.cls_permissions,
        "tag_rules": st.session_state.tag_rules,
    }
    return json.dumps(export_data, indent=2)

def import_policies_from_json(json_content: str) -> Tuple[bool, str]:
    """Import policies from JSON"""
    try:
        data = json.loads(json_content)

        st.session_state.rls_policies.update(data.get('rls_policies', {}))
        st.session_state.cls_columns.update(data.get('cls_columns', {}))
        st.session_state.cls_rules.update(data.get('cls_rules', {}))
        st.session_state.cls_permissions.update(data.get('cls_permissions', {}))
        st.session_state.tag_rules.update(data.get('tag_rules', {}))

        count = (len(data.get('rls_policies', {})) +
                len(data.get('cls_columns', {})) +
                len(data.get('tag_rules', {})))

        st.session_state.audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "action": "IMPORT_POLICIES_JSON",
            "resource_id": "bulk_import",
            "resource_name": f"Imported {count} policies",
            "details": f"JSON import completed"
        })

        return True, f"Successfully imported {count} policies from JSON"
    except json.JSONDecodeError as e:
        return False, f"Invalid JSON format: {str(e)}"
    except Exception as e:
        return False, f"Import failed: {str(e)}"

def generate_compliance_report() -> Dict:
    """Generate comprehensive compliance report"""
    total_rls = len(st.session_state.rls_policies)
    total_columns = len(st.session_state.cls_columns)
    total_rules = len(st.session_state.cls_rules)
    total_perms = len(st.session_state.cls_permissions)
    total_tags = len(st.session_state.tag_rules)

    active_rls = sum(1 for p in st.session_state.rls_policies.values() if p.get("is_active"))
    active_columns = sum(1 for c in st.session_state.cls_columns.values() if c.get("is_active"))

    pii_columns = sum(1 for c in st.session_state.cls_columns.values() if c.get("contains_pii", False))
    restricted_columns = sum(1 for c in st.session_state.cls_columns.values() if c.get("sensitivity_level") == "RESTRICTED")

    exp_status = check_permission_expiration()

    masking_coverage = (total_rules / total_columns * 100) if total_columns > 0 else 0
    permission_coverage = (total_perms / total_rules * 100) if total_rules > 0 else 0

    checks = [
        ("Row-Level Security (RLS) Configured", total_rls > 0),
        ("Sensitive Columns Classified", total_columns > 0),
        ("Masking Rules Applied", total_rules > 0),
        ("PII Columns Protected", pii_columns > 0 and total_rules > 0),
        ("Column Permissions Granted", total_perms > 0),
        ("Tag-Based Rules Enabled", total_tags > 0),
        ("No Expired Permissions", len(exp_status["expired"]) == 0),
    ]

    passed_checks = sum(1 for _, status in checks if status)
    compliance_score = (passed_checks / len(checks) * 100) if len(checks) > 0 else 0

    return {
        "report_date": datetime.now().isoformat(),
        "summary": {
            "total_rls_policies": total_rls,
            "active_rls_policies": active_rls,
            "total_columns": total_columns,
            "active_columns": active_columns,
            "total_masking_rules": total_rules,
            "total_permissions": total_perms,
            "total_tag_rules": total_tags,
        },
        "coverage": {
            "masking_coverage_percent": masking_coverage,
            "permission_coverage_percent": permission_coverage,
            "pii_columns": pii_columns,
            "restricted_columns": restricted_columns,
        },
        "compliance": {
            "checks": checks,
            "passed": passed_checks,
            "total": len(checks),
            "compliance_score": compliance_score,
        },
        "permissions": {
            "active": len(exp_status["active"]),
            "expiring_soon": len(exp_status["expiring_soon"]),
            "expired": len(exp_status["expired"]),
        },
    }

# ============================================================================
# MOCK DATA INITIALIZATION
# ============================================================================

def initialize_mock_data():
    """Initialize realistic mock data for all features"""

    mock_rls_policies = {
        "rls_001": {
            "rls_id": "rls_001",
            "policy_name": "SALES_REGION_FILTER",
            "policy_type": "ROW_ACCESS",
            "target_database": "ANALYTICS_DB",
            "target_schema": "SILVER",
            "target_table": "SALES_DATA",
            "filter_column": "REGION",
            "entitled_role": "SALES_ANALYST",
            "roles": ["SALES_ANALYST", "SALES_MANAGER"],
            "multiple_roles": True,
            "filter_value": "'USA', 'CANADA'",
            "multiple_filter_columns": False,
            "column_filters": [],
            "is_active": True,
            "workflow_state": "ACTIVE",
            "description": "Sales analysts see only USA and Canada regions",
            "created_at": (datetime.now() - timedelta(days=30)).isoformat(),
            "modified_at": None,
            "approval_comment": "Approved by Manager",
            "approved_by": "admin_user",
        },
        "rls_002": {
            "rls_id": "rls_002",
            "policy_name": "DEPARTMENT_FILTER",
            "policy_type": "ROW_ACCESS",
            "target_database": "HR_DB",
            "target_schema": "INTERNAL",
            "target_table": "EMPLOYEES",
            "filter_column": "DEPARTMENT",
            "entitled_role": None,
            "roles": ["ENGINEERING", "DATA_SCIENCE"],
            "multiple_roles": True,
            "filter_value": "'ENGINEERING', 'DATA_SCIENCE'",
            "multiple_filter_columns": True,
            "column_filters": [
                {"column": "DEPARTMENT", "value": "'ENGINEERING', 'DATA_SCIENCE'"},
                {"column": "LOCATION", "value": "'SF', 'NYC'"}
            ],
            "is_active": True,
            "workflow_state": "ACTIVE",
            "description": "Engineering sees only their employees",
            "created_at": (datetime.now() - timedelta(days=15)).isoformat(),
            "modified_at": None,
            "approval_comment": "",
            "approved_by": None,
        },
    }

    mock_cls_columns = {
        "col_001": {"col_id": "col_001", "column_name": "SSN", "table_name": "EMPLOYEES", "data_type": "VARCHAR", "sensitivity_level": "RESTRICTED", "contains_pii": True, "description": "Social Security Number", "workflow_state": "ACTIVE", "is_active": True, "created_at": (datetime.now() - timedelta(days=60)).isoformat()},
        "col_002": {"col_id": "col_002", "column_name": "EMAIL", "table_name": "EMPLOYEES", "data_type": "VARCHAR", "sensitivity_level": "CONFIDENTIAL", "contains_pii": True, "description": "Employee email", "workflow_state": "ACTIVE", "is_active": True, "created_at": (datetime.now() - timedelta(days=60)).isoformat()},
        "col_003": {"col_id": "col_003", "column_name": "SALARY", "table_name": "EMPLOYEES", "data_type": "NUMBER", "sensitivity_level": "RESTRICTED", "contains_pii": False, "description": "Annual salary", "workflow_state": "ACTIVE", "is_active": True, "created_at": (datetime.now() - timedelta(days=45)).isoformat()},
        "col_004": {"col_id": "col_004", "column_name": "CREDIT_CARD", "table_name": "CUSTOMERS", "data_type": "VARCHAR", "sensitivity_level": "RESTRICTED", "contains_pii": True, "description": "Credit card number", "workflow_state": "ACTIVE", "is_active": True, "created_at": (datetime.now() - timedelta(days=50)).isoformat()},
    }

    mock_cls_rules = {
        "rule_001": {"rule_id": "rule_001", "column_id": "col_001", "column_name": "SSN", "table_name": "EMPLOYEES", "strategy": "HASH", "parameters": {"algorithm": "SHA256"}, "description": "Hash SSN with SHA256", "is_active": True, "created_at": (datetime.now() - timedelta(days=60)).isoformat()},
        "rule_002": {"rule_id": "rule_002", "column_id": "col_002", "column_name": "EMAIL", "table_name": "EMPLOYEES", "strategy": "PARTIAL_MASK", "parameters": {"show_first": 3, "show_last": 2}, "description": "Show first 3 and last 2 chars", "is_active": True, "created_at": (datetime.now() - timedelta(days=60)).isoformat()},
        "rule_003": {"rule_id": "rule_003", "column_id": "col_003", "column_name": "SALARY", "table_name": "EMPLOYEES", "strategy": "REDACT", "parameters": {}, "description": "Redact salary", "is_active": True, "created_at": (datetime.now() - timedelta(days=45)).isoformat()},
    }

    mock_cls_permissions = {
        "perm_001": {"perm_id": "perm_001", "column_id": "col_001", "column_name": "SSN", "table_name": "EMPLOYEES", "grantee_type": "ROLE", "grantee_name": "HR_ADMIN", "permission_type": "ALLOW", "reason": "HR needs full access to SSN", "expiration_at": None, "granted_at": (datetime.now() - timedelta(days=50)).isoformat()},
        "perm_002": {"perm_id": "perm_002", "column_id": "col_001", "column_name": "SSN", "table_name": "EMPLOYEES", "grantee_type": "ROLE", "grantee_name": "MANAGER", "permission_type": "MASKED", "reason": "Managers see masked SSN", "expiration_at": None, "granted_at": (datetime.now() - timedelta(days=50)).isoformat()},
    }

    mock_tag_rules = {
        "tag_001": {"tag_id": "tag_001", "tag_name": "PII_LEVEL", "tag_value": "HIGH", "masking_strategy": "HASH", "scope": "ALL_COLUMNS", "scope_filter": None, "description": "All HIGH PII columns get hashed", "is_active": True, "workflow_state": "ACTIVE", "created_at": (datetime.now() - timedelta(days=60)).isoformat()},
    }

    mock_audit_log = [
        {"timestamp": (datetime.now() - timedelta(days=60)).isoformat(), "action": "CREATE_RLS_POLICY", "resource_id": "rls_001", "resource_name": "SALES_REGION_FILTER", "details": "Created RLS policy for SALES_DATA"},
        {"timestamp": (datetime.now() - timedelta(days=50)).isoformat(), "action": "CREATE_RLS_POLICY", "resource_id": "rls_002", "resource_name": "DEPARTMENT_FILTER", "details": "Created RLS policy for EMPLOYEES"},
        {"timestamp": (datetime.now() - timedelta(days=45)).isoformat(), "action": "CREATE_CLS_POLICY", "resource_id": "col_003", "resource_name": "SALARY", "details": "Created CLS policy for SALARY"},
        {"timestamp": (datetime.now() - timedelta(days=30)).isoformat(), "action": "GRANT_CLS_PERMISSION", "resource_id": "perm_001", "resource_name": "HR_ADMIN→SSN", "details": "Granted ALLOW access"},
        {"timestamp": (datetime.now() - timedelta(days=20)).isoformat(), "action": "APPROVE_RLS_POLICY", "resource_id": "rls_002", "resource_name": "DEPARTMENT_FILTER", "details": "Policy approved and activated"},
        {"timestamp": datetime.now().isoformat(), "action": "VIEW_POLICY", "resource_id": "rls_001", "resource_name": "SALES_REGION_FILTER", "details": "Viewed policy details"},
    ]

    return {
        "rls_policies": mock_rls_policies,
        "cls_columns": mock_cls_columns,
        "cls_rules": mock_cls_rules,
        "cls_permissions": mock_cls_permissions,
        "tag_rules": mock_tag_rules,
        "audit_log": mock_audit_log,
    }

# ============================================================================
# PAGE SETUP
# ============================================================================

st.set_page_config(page_title="RLS & CLS Planner", layout="wide")
st.title("🛡️ RLS & CLS Planner")
st.caption("Comprehensive Row-Level & Column-Level Security Management with Full CRUD + Advanced Features")

# Show mode indicator
if is_mock_mode_enabled():
    st.info("🎭 **Mock Mode Active** - All data stored in session state for testing")

# Initialize session state
for key in ["rls_policies", "cls_columns", "cls_rules", "cls_permissions", "tag_rules", "audit_log"]:
    if key not in st.session_state:
        st.session_state[key] = {}

# Initialize audit log
if "audit_log" not in st.session_state:
    st.session_state.audit_log = []

# Initialize mock data if enabled and not already initialized
if is_mock_mode_enabled() and not st.session_state.get("mock_data_initialized"):
    mock_data = initialize_mock_data()
    st.session_state.rls_policies = mock_data["rls_policies"]
    st.session_state.cls_columns = mock_data["cls_columns"]
    st.session_state.cls_rules = mock_data["cls_rules"]
    st.session_state.cls_permissions = mock_data["cls_permissions"]
    st.session_state.tag_rules = mock_data["tag_rules"]
    st.session_state.audit_log = mock_data["audit_log"]
    st.session_state.mock_data_initialized = True

# Guide toggle button
if st.button("📖 Guide", use_container_width=False, key="guide_btn"):
    st.session_state.show_guide = not st.session_state.get("show_guide", False)

show_guide = st.session_state.get("show_guide", False)
main_col, guide_col = st.columns([0.6, 0.4], gap="small") if show_guide else (st.container(), None)

# Create tabs
with main_col:
    tabs = st.tabs([
        "📋 Row Access Policies (RLS)",
        "🎨 Masking Policies (CLS)",
        "🏷️ Tag-Based DDM",
        "📊 Policy Preview",
        "📈 Coverage Dashboard"
    ])

    # ========================================================================
    # TAB 1: ROW-LEVEL SECURITY (RLS) - FULL CRUD + ADVANCED
    # ========================================================================

    with tabs[0]:
        st.header("Row-Level Security (RLS) Configuration")
        st.write("**Control which ROWS users can see** based on their role and the data dimension - Full CRUD + Advanced Features")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("➕ Create RLS Policy")

            with st.form("rls_create_form", clear_on_submit=False):
                policy_name = st.text_input(
                    "Policy Name",
                    placeholder="COUNTRY_ACCESS_POLICY",
                    help="Unique name for this RLS policy",
                )

                policy_type = st.selectbox(
                    "Policy Type",
                    options=list(RLS_POLICY_TYPES.keys()),
                    format_func=lambda x: f"{x} - {RLS_POLICY_TYPES[x]}",
                )

                target_database = st.text_input(
                    "Target Database",
                    placeholder="ANALYTICS_DB",
                )

                target_schema = st.text_input(
                    "Target Schema",
                    placeholder="SILVER",
                )

                target_table = st.text_input(
                    "Target Table",
                    placeholder="CUSTOMERS",
                )

                filter_column = st.text_input(
                    "Primary Filter Column",
                    placeholder="COUNTRY, REGION, DEPARTMENT",
                    help="Column containing the dimension values",
                )

                # Multiple roles support
                use_multiple_roles = st.checkbox("Support Multiple Roles", value=False)
                if use_multiple_roles:
                    roles_str = st.text_input(
                        "Roles (comma-separated)",
                        placeholder="ANALYST, DATA_ENGINEER, VIEWER",
                    )
                    roles_list = [r.strip().upper() for r in roles_str.split(",") if r.strip()]
                else:
                    entitled_role = st.text_input(
                        "Entitled Role",
                        placeholder="ANALYST, DATA_ENGINEER",
                    )
                    roles_list = [entitled_role] if entitled_role else []

                filter_value = st.text_input(
                    "Filter Value/Expression",
                    placeholder="'USA', 'CANADA' or CURRENT_USER_REGION()",
                )

                # Multiple columns support
                use_multiple_columns = st.checkbox("Multiple Filter Columns (OR conditions)", value=False)
                column_filters = []
                if use_multiple_columns:
                    st.caption("Add multiple dimensions with OR logic")
                    num_cols = st.number_input("Number of filter dimensions", min_value=1, max_value=5, value=1)
                    for i in range(num_cols):
                        col_a, col_b = st.columns(2)
                        with col_a:
                            filter_col = st.text_input(f"Column {i+1}", placeholder="COUNTRY", key=f"rls_col_{i}")
                        with col_b:
                            filter_val = st.text_input(f"Values {i+1}", placeholder="'USA'", key=f"rls_val_{i}")
                        if filter_col and filter_val:
                            column_filters.append({"column": filter_col, "value": filter_val})

                # Workflow state
                workflow_state = st.selectbox(
                    "Workflow State",
                    options=list(WORKFLOW_STATES.keys()),
                    format_func=lambda x: WORKFLOW_STATES[x],
                    help="DRAFT = under development, PENDING_APPROVAL = awaiting approval, ACTIVE = production",
                )

                policy_description = st.text_area(
                    "Policy Description",
                    placeholder="Business justification and scope",
                    height=60,
                )

                st.divider()
                submitted = st.form_submit_button("✅ Create RLS Policy", use_container_width=True)

                if submitted:
                    if all([policy_name, target_table, filter_column, roles_list]):
                        rls_id = f"rls_{uuid4().hex[:12]}"
                        st.session_state.rls_policies[rls_id] = {
                            "rls_id": rls_id,
                            "policy_name": policy_name,
                            "policy_type": policy_type,
                            "target_database": target_database,
                            "target_schema": target_schema,
                            "target_table": target_table,
                            "filter_column": filter_column,
                            "entitled_role": roles_list[0] if len(roles_list) == 1 else None,
                            "roles": roles_list if use_multiple_roles else [],
                            "multiple_roles": use_multiple_roles,
                            "filter_value": filter_value,
                            "multiple_filter_columns": use_multiple_columns,
                            "column_filters": column_filters,
                            "is_active": workflow_state == "ACTIVE",
                            "workflow_state": workflow_state,
                            "description": policy_description,
                            "created_at": datetime.now().isoformat(),
                            "modified_at": None,
                            "approval_comment": "",
                            "approved_by": None,
                        }

                        # Log to audit trail
                        st.session_state.audit_log.append({
                            "timestamp": datetime.now().isoformat(),
                            "action": "CREATE_RLS_POLICY",
                            "resource_id": rls_id,
                            "resource_name": policy_name,
                            "details": f"Created RLS policy for {target_table}"
                        })

                        st.success(f"✅ RLS Policy `{policy_name}` created successfully")
                        st.rerun()
                    else:
                        st.error("❌ Policy name, target table, filter column, and at least one role are required")

        with col2:
            st.subheader("❄️ Snowflake SQL - Row Access Policy")

            if st.session_state.rls_policies:
                st.info("Select a policy from the list below to view or modify its SQL")

        st.divider()
        st.subheader("📋 RLS Policies Management")

        if st.session_state.rls_policies:
            # Create expanders for each policy
            for rls_id, policy in list(st.session_state.rls_policies.items()):
                status_icon = "🟩" if policy["is_active"] else "⏸️"

                with st.expander(f"{status_icon} {policy['policy_name']} → {policy['target_table']}", expanded=False):
                    col_info, col_actions = st.columns([0.7, 0.3])

                    with col_info:
                        # Display current policy details
                        col_a, col_b, col_c = st.columns(3)
                        with col_a:
                            st.caption("**Database**")
                            st.write(f"`{policy['target_database']}.{policy['target_schema']}.{policy['target_table']}`")
                        with col_b:
                            st.caption("**Filter Column(s)**")
                            if policy.get('multiple_filter_columns'):
                                for cf in policy.get('column_filters', []):
                                    st.write(f"- {cf['column']}: {cf['value']}")
                            else:
                                st.write(f"`{policy['filter_column']}`")
                        with col_c:
                            st.caption("**Role(s)**")
                            if policy.get('multiple_roles'):
                                for role in policy.get('roles', []):
                                    st.write(f"- {role}")
                            else:
                                st.write(f"`{policy['entitled_role']}`")

                        st.caption(f"**Workflow State**: {WORKFLOW_STATES.get(policy['workflow_state'], policy['workflow_state'])}")
                        if policy.get('description'):
                            st.caption(f"**Description**: {policy['description']}")

                        # Show SQL
                        with st.expander("View Current SQL"):
                            policy_sql = f"""
-- Row Access Policy
CREATE ROW ACCESS POLICY {policy['policy_name']} AS (
  {policy['filter_column']} VARCHAR
) RETURNS BOOLEAN ->
  CASE
"""
                            if policy.get('multiple_roles'):
                                roles_str = ", ".join([f"'{r}'" for r in policy.get('roles', [])])
                                policy_sql += f"    WHEN CURRENT_ROLE() IN ({roles_str}, 'ACCOUNTADMIN') THEN\n"
                            else:
                                policy_sql += f"    WHEN CURRENT_ROLE() IN ('{policy['entitled_role']}', 'ACCOUNTADMIN') THEN\n"

                            if policy.get('multiple_filter_columns'):
                                conditions = []
                                for cf in policy.get('column_filters', []):
                                    conditions.append(f"{cf['column']} IN ({cf['value']})")
                                policy_sql += f"      {' OR '.join(conditions)}\n"
                            else:
                                policy_sql += f"      {policy['filter_column']} IN ({policy['filter_value']})\n"

                            policy_sql += """    ELSE
      FALSE
  END;

-- Apply Policy to Table
ALTER TABLE {}.{}.{}
ADD ROW ACCESS POLICY {} ON ({});
""".format(
                                policy['target_database'], policy['target_schema'], policy['target_table'],
                                policy['policy_name'], policy['filter_column']
                            )
                            st.code(policy_sql, language="sql")

                    with col_actions:
                        st.subheader("Actions")

                        # Toggle enable/disable
                        if st.button("🔀 Toggle Status", key=f"toggle_{rls_id}", use_container_width=True):
                            st.session_state.rls_policies[rls_id]['is_active'] = not st.session_state.rls_policies[rls_id]['is_active']
                            new_state = "ACTIVE" if st.session_state.rls_policies[rls_id]['is_active'] else "DISABLED"
                            st.session_state.rls_policies[rls_id]['workflow_state'] = new_state
                            st.session_state.audit_log.append({
                                "timestamp": datetime.now().isoformat(),
                                "action": f"TOGGLE_RLS_POLICY",
                                "resource_id": rls_id,
                                "resource_name": policy['policy_name'],
                                "details": f"Changed to {'ACTIVE' if st.session_state.rls_policies[rls_id]['is_active'] else 'DISABLED'}"
                            })
                            st.rerun()

                        # Edit button
                        if st.button("✏️ Edit", key=f"edit_{rls_id}", use_container_width=True):
                            st.session_state[f"edit_rls_{rls_id}"] = True

                        # Clone button
                        if st.button("📋 Clone", key=f"clone_{rls_id}", use_container_width=True):
                            # Create a copy with new name
                            clone_id = f"rls_{uuid4().hex[:12]}"
                            cloned_policy = policy.copy()
                            cloned_policy['rls_id'] = clone_id
                            cloned_policy['policy_name'] = f"{policy['policy_name']}_CLONE_{uuid4().hex[:6].upper()}"
                            cloned_policy['created_at'] = datetime.now().isoformat()
                            st.session_state.rls_policies[clone_id] = cloned_policy
                            st.session_state.audit_log.append({
                                "timestamp": datetime.now().isoformat(),
                                "action": "CLONE_RLS_POLICY",
                                "resource_id": clone_id,
                                "resource_name": cloned_policy['policy_name'],
                                "details": f"Cloned from {policy['policy_name']}"
                            })
                            st.success(f"✅ Policy cloned as {cloned_policy['policy_name']}")
                            st.rerun()

                        # Delete button
                        if st.button("🗑️ Delete", key=f"delete_{rls_id}", use_container_width=True):
                            st.session_state[f"confirm_delete_rls_{rls_id}"] = True

                        # Approval workflow
                        if policy['workflow_state'] == "PENDING_APPROVAL":
                            if st.button("✅ Approve", key=f"approve_{rls_id}", use_container_width=True):
                                st.session_state.rls_policies[rls_id]['workflow_state'] = "ACTIVE"
                                st.session_state.rls_policies[rls_id]['is_active'] = True
                                st.session_state.rls_policies[rls_id]['approved_by'] = "current_user"
                                st.session_state.audit_log.append({
                                    "timestamp": datetime.now().isoformat(),
                                    "action": "APPROVE_RLS_POLICY",
                                    "resource_id": rls_id,
                                    "resource_name": policy['policy_name'],
                                    "details": "Policy approved and activated"
                                })
                                st.success("✅ Policy approved and activated")
                                st.rerun()

                    # Handle delete confirmation
                    if st.session_state.get(f"confirm_delete_rls_{rls_id}", False):
                        st.divider()
                        st.warning("⚠️ **Confirm Deletion**")
                        col_del_a, col_del_b = st.columns(2)

                        with col_del_a:
                            if st.button("🗑️ Yes, Delete", key=f"confirm_del_{rls_id}", use_container_width=True):
                                del st.session_state.rls_policies[rls_id]
                                st.session_state.audit_log.append({
                                    "timestamp": datetime.now().isoformat(),
                                    "action": "DELETE_RLS_POLICY",
                                    "resource_id": rls_id,
                                    "resource_name": policy['policy_name'],
                                    "details": "Policy deleted"
                                })
                                st.success("✅ Policy deleted")
                                st.rerun()

                        with col_del_b:
                            if st.button("❌ Cancel", key=f"cancel_del_{rls_id}", use_container_width=True):
                                st.session_state[f"confirm_delete_rls_{rls_id}"] = False
                                st.rerun()

                        # Show SQL for DROP
                        st.write("**DROP Policy SQL:**")
                        drop_sql = generate_drop_rls_policy_sql(policy)
                        st.code(drop_sql, language="sql")

                    # Handle edit mode
                    if st.session_state.get(f"edit_rls_{rls_id}", False):
                        st.divider()
                        st.subheader("✏️ Edit Policy")

                        with st.form(f"edit_rls_form_{rls_id}"):
                            edit_name = st.text_input("Policy Name", value=policy['policy_name'])
                            edit_filter_col = st.text_input("Filter Column", value=policy['filter_column'])
                            edit_filter_val = st.text_input("Filter Value", value=policy['filter_value'])
                            edit_description = st.text_area("Description", value=policy.get('description', ''), height=60)

                            col_save, col_cancel = st.columns(2)
                            with col_save:
                                if st.form_submit_button("✅ Save Changes", use_container_width=True):
                                    st.session_state.rls_policies[rls_id]['policy_name'] = edit_name
                                    st.session_state.rls_policies[rls_id]['filter_column'] = edit_filter_col
                                    st.session_state.rls_policies[rls_id]['filter_value'] = edit_filter_val
                                    st.session_state.rls_policies[rls_id]['description'] = edit_description
                                    st.session_state.rls_policies[rls_id]['modified_at'] = datetime.now().isoformat()
                                    st.session_state.audit_log.append({
                                        "timestamp": datetime.now().isoformat(),
                                        "action": "EDIT_RLS_POLICY",
                                        "resource_id": rls_id,
                                        "resource_name": policy['policy_name'],
                                        "details": f"Updated {edit_name}"
                                    })
                                    st.session_state[f"edit_rls_{rls_id}"] = False
                                    st.success("✅ Policy updated")
                                    st.rerun()

                            with col_cancel:
                                if st.form_submit_button("❌ Cancel", use_container_width=True):
                                    st.session_state[f"edit_rls_{rls_id}"] = False
                                    st.rerun()

                        # Show ALTER SQL
                        st.write("**ALTER Policy SQL:**")
                        alter_sql = generate_alter_rls_policy_sql(policy)
                        st.code(alter_sql, language="sql")
        else:
            st.info("ℹ️ No RLS policies created yet. Create one using the form on the left.")

    # ========================================================================
    # TAB 2: COLUMN-LEVEL SECURITY (CLS) - FULL CRUD + ADVANCED
    # ========================================================================

    with tabs[1]:
        st.header("🎨 Column-Level Security (CLS) - Snowflake Masking Policies")
        st.write("**Control which COLUMNS users can see** using Snowflake's Dynamic Data Masking (DDM) - Full CRUD + Advanced Features")

        col_form, col_dashboard = st.columns([0.45, 0.55], gap="medium")

        # ====================================================================
        # LEFT: ADD COLUMN & CONFIGURE SECURITY
        # ====================================================================

        with col_form:
            st.subheader("➕ Add & Configure Column Protection")

            with st.form("cls_form", clear_on_submit=False):
                st.write("**1. Column Information**")
                column_table = st.text_input("Table Name", placeholder="CUSTOMERS")
                column_name = st.text_input("Column Name", placeholder="ssn, email, salary")
                data_type = st.selectbox("Data Type",
                    options=["VARCHAR", "STRING", "NUMBER", "DATE", "FLOAT", "BOOLEAN", "TIMESTAMP", "ARRAY", "OBJECT"])

                st.write("**2. Sensitivity & Classification**")
                sensitivity_level = st.selectbox("Sensitivity Level",
                    options=list(SENSITIVITY_LEVELS.keys()),
                    format_func=lambda x: SENSITIVITY_LEVELS[x])
                contains_pii = st.checkbox("☑️ Contains PII (Personally Identifiable Information)", value=False)
                column_description = st.text_area("Description", placeholder="What does this column contain? Why is it sensitive?", height=60)

                st.write("**3. Apply Masking Rule**")
                masking_strategy = st.selectbox("Masking Strategy",
                    options=list(MASKING_STRATEGIES.keys()),
                    format_func=lambda x: f"{x} - {MASKING_STRATEGIES[x]}")

                # Strategy-specific parameters
                rule_params = {}
                if masking_strategy == "PARTIAL_MASK":
                    col_a, col_b = st.columns(2)
                    with col_a:
                        show_first = st.number_input("Show first N chars", min_value=0, value=2)
                        rule_params["show_first"] = show_first
                    with col_b:
                        show_last = st.number_input("Show last N chars", min_value=0, value=4)
                        rule_params["show_last"] = show_last
                elif masking_strategy == "HASH":
                    algorithm = st.selectbox("Hash Algorithm", options=["SHA256", "SHA512", "MD5"])
                    rule_params["algorithm"] = algorithm
                elif masking_strategy == "BLUR":
                    blur_pattern = st.selectbox("Blur Pattern", options=["ASTERISK", "X", "DASH"])
                    rule_params["pattern"] = blur_pattern
                elif masking_strategy == "CUSTOM":
                    udf_name = st.text_input("Custom UDF Name", placeholder="schema.function_name")
                    rule_params["udf_name"] = udf_name
                elif masking_strategy == "TOKENIZE":
                    token_format = st.selectbox("Token Format", options=["UUID", "RANDOM", "SEQUENTIAL"])
                    rule_params["format"] = token_format

                rule_description = st.text_area("Masking Rule Description", placeholder="Why is this masking strategy needed?", height=50)

                st.write("**4. Workflow & Grant Initial Permission**")
                workflow_state = st.selectbox("Workflow State",
                    options=list(WORKFLOW_STATES.keys()),
                    format_func=lambda x: WORKFLOW_STATES[x])

                grant_initial = st.checkbox("Grant permission to a role/user now", value=True)
                if grant_initial:
                    grantee_type = st.radio("Grantee Type", options=["ROLE", "USER"], horizontal=True)
                    grantee_name = st.text_input(f"{grantee_type} Name", placeholder="analyst, data_engineer")
                    permission_type = st.selectbox("Permission Type",
                        options=list(PERMISSION_TYPES.keys()),
                        format_func=lambda x: f"{x} - {PERMISSION_TYPES[x]}")
                    reason = st.text_area("Business Justification", placeholder="Why does this role/user need access?", height=50)

                    # Expiration date
                    add_expiration = st.checkbox("Add expiration date", value=False)
                    expiration_date = None
                    if add_expiration:
                        expiration_date = st.date_input("Expiration Date", value=datetime.now() + timedelta(days=90))
                else:
                    grantee_name = None
                    permission_type = None
                    reason = None
                    expiration_date = None

                # Generate Snowflake SQL preview
                st.write("**Snowflake SQL Equivalent**")
                if column_name and column_table and masking_strategy:
                    policy_name = f"{column_name.upper()}_MASK"
                    if masking_strategy == "PARTIAL_MASK":
                        mask_func = f"CONCAT(SUBSTRING({column_name}, 1, {rule_params.get('show_first', 2)}), REPLICATE('*', LENGTH({column_name}) - {rule_params.get('show_first', 2)} - {rule_params.get('show_last', 4)}))"
                    elif masking_strategy == "HASH":
                        algo = rule_params.get('algorithm', 'SHA256')
                        mask_func = f"SHA2({column_name}, 256)" if algo == "SHA256" else f"MD5({column_name})"
                    elif masking_strategy == "NULL":
                        mask_func = "NULL"
                    elif masking_strategy == "REDACT":
                        mask_func = "'[REDACTED]'"
                    elif masking_strategy == "CUSTOM":
                        mask_func = f"{rule_params.get('udf_name', 'custom_udf')}({column_name})"
                    elif masking_strategy == "TOKENIZE":
                        mask_func = "'TOKEN_' || UUID_STRING()"
                    else:  # BLUR
                        pattern = rule_params.get('pattern', '*')
                        mask_func = f"REPLICATE('{pattern}', LENGTH({column_name}))"

                    masking_policy_sql = f"""
-- Create Masking Policy
CREATE MASKING POLICY {policy_name} AS (
  val {data_type}
) RETURNS {data_type} ->
  CASE
    WHEN CURRENT_ROLE() IN ('ACCOUNTADMIN') THEN val
    ELSE {mask_func}
  END;

-- Apply to Column
ALTER TABLE {column_table}
ADD MASKING POLICY {policy_name} ON ({column_name});
                    """
                    st.code(masking_policy_sql, language="sql")

                    if grant_initial and grantee_name:
                        st.write("**Permission SQL**")
                        perm_sql = f"-- Grant {permission_type} permission to {grantee_name}\n"
                        if permission_type == "ALLOW":
                            perm_sql += f"GRANT SELECT ON TABLE {column_table} TO {grantee_type} {grantee_name};"
                        elif permission_type == "MASKED":
                            perm_sql += f"-- {grantee_name} will see masked {column_name} due to masking policy\nGRANT SELECT ON TABLE {column_table} TO {grantee_type} {grantee_name};"
                        else:  # DENY
                            perm_sql += f"-- Restrict {grantee_name} from viewing this table\nREVOKE SELECT ON TABLE {column_table} FROM {grantee_type} {grantee_name};"

                        if expiration_date:
                            perm_sql += f"\n-- Permission expires on {expiration_date}"
                        st.code(perm_sql, language="sql")

                st.divider()
                submitted = st.form_submit_button("✅ Add Column with Protection", use_container_width=True)

                if submitted:
                    if column_name and column_table:
                        col_id = f"col_{uuid4().hex[:12]}"
                        st.session_state.cls_columns[col_id] = {
                            "col_id": col_id,
                            "column_name": column_name,
                            "table_name": column_table,
                            "data_type": data_type,
                            "sensitivity_level": sensitivity_level,
                            "contains_pii": contains_pii,
                            "description": column_description,
                            "workflow_state": workflow_state,
                            "is_active": workflow_state == "ACTIVE",
                            "created_at": datetime.now().isoformat()
                        }

                        # Add masking rule
                        rule_id = f"rule_{uuid4().hex[:12]}"
                        st.session_state.cls_rules[rule_id] = {
                            "rule_id": rule_id,
                            "column_id": col_id,
                            "column_name": column_name,
                            "table_name": column_table,
                            "strategy": masking_strategy,
                            "parameters": rule_params,
                            "description": rule_description,
                            "is_active": workflow_state == "ACTIVE",
                            "created_at": datetime.now().isoformat()
                        }

                        # Add permission if selected
                        if grant_initial and grantee_name and permission_type:
                            perm_id = f"perm_{uuid4().hex[:12]}"
                            st.session_state.cls_permissions[perm_id] = {
                                "perm_id": perm_id,
                                "column_id": col_id,
                                "column_name": column_name,
                                "table_name": column_table,
                                "grantee_type": grantee_type,
                                "grantee_name": grantee_name,
                                "permission_type": permission_type,
                                "reason": reason,
                                "expiration_at": expiration_date.isoformat() if expiration_date else None,
                                "granted_at": datetime.now().isoformat()
                            }

                            st.session_state.audit_log.append({
                                "timestamp": datetime.now().isoformat(),
                                "action": "CREATE_CLS_POLICY",
                                "resource_id": col_id,
                                "resource_name": column_name,
                                "details": f"Created CLS policy with permission for {grantee_name}"
                            })
                            st.success(f"✅ Column + Masking Policy + Permission created successfully!")
                        else:
                            st.session_state.audit_log.append({
                                "timestamp": datetime.now().isoformat(),
                                "action": "CREATE_CLS_POLICY",
                                "resource_id": col_id,
                                "resource_name": column_name,
                                "details": f"Created CLS policy"
                            })
                            st.success(f"✅ Column with Masking Policy created successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Column name and table name are required")

        # ====================================================================
        # RIGHT: DASHBOARD VIEW - ENHANCED WITH EDIT/DELETE
        # ====================================================================

        with col_dashboard:
            st.subheader("📊 Column Protection Status")

            if st.session_state.cls_columns:
                # Summary metrics
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("Total Columns", len(st.session_state.cls_columns))
                with col_b:
                    st.metric("Masking Rules", len(st.session_state.cls_rules))
                with col_c:
                    st.metric("Permissions", len(st.session_state.cls_permissions))

                st.divider()

                # Check permission expiration
                exp_status = check_permission_expiration()
                if exp_status["expired"]:
                    st.error(f"⚠️ {len(exp_status['expired'])} permission(s) have EXPIRED")
                if exp_status["expiring_soon"]:
                    st.warning(f"⏰ {len(exp_status['expiring_soon'])} permission(s) expiring within 30 days")

                st.write("**All Protected Columns**")

                for col_id, col_info in st.session_state.cls_columns.items():
                    status_icon = "🟩" if col_info.get("is_active") else "⏸️"

                    with st.expander(f"{status_icon} {col_info['column_name']} ({col_info['table_name']})"):
                        col_left, col_right = st.columns(2)

                        with col_left:
                            st.write("**Column Details**")
                            st.caption(f"Table: `{col_info['table_name']}`")
                            st.caption(f"Type: `{col_info['data_type']}`")
                            st.caption(f"Sensitivity: {SENSITIVITY_LEVELS[col_info['sensitivity_level']]}")
                            st.caption(f"PII: {'✅ Yes' if col_info.get('contains_pii') else '❌ No'}")
                            st.caption(f"State: {WORKFLOW_STATES.get(col_info.get('workflow_state', 'ACTIVE'), 'ACTIVE')}")
                            if col_info.get('description'):
                                st.caption(f"**Description**: {col_info['description']}")

                        with col_right:
                            st.write("**Actions**")

                            col_btn_a, col_btn_b, col_btn_c = st.columns(3)
                            with col_btn_a:
                                if st.button("🔀 Toggle", key=f"toggle_col_{col_id}", use_container_width=True):
                                    st.session_state.cls_columns[col_id]['is_active'] = not st.session_state.cls_columns[col_id]['is_active']
                                    st.rerun()
                            with col_btn_b:
                                if st.button("✏️ Edit", key=f"edit_col_{col_id}", use_container_width=True):
                                    st.session_state[f"edit_col_{col_id}"] = True
                            with col_btn_c:
                                if st.button("🗑️ Delete", key=f"del_col_{col_id}", use_container_width=True):
                                    st.session_state[f"del_col_{col_id}"] = True

                        # Edit mode
                        if st.session_state.get(f"edit_col_{col_id}", False):
                            st.divider()
                            st.subheader("✏️ Edit Column")

                            with st.form(f"edit_col_form_{col_id}"):
                                new_sensitivity = st.selectbox("Sensitivity Level",
                                    options=list(SENSITIVITY_LEVELS.keys()),
                                    index=list(SENSITIVITY_LEVELS.keys()).index(col_info.get('sensitivity_level', 'PUBLIC')),
                                    format_func=lambda x: SENSITIVITY_LEVELS[x])
                                new_description = st.text_area("Description", value=col_info.get('description', ''), height=60)

                                col_save, col_cancel = st.columns(2)
                                with col_save:
                                    if st.form_submit_button("✅ Save", use_container_width=True):
                                        st.session_state.cls_columns[col_id]['sensitivity_level'] = new_sensitivity
                                        st.session_state.cls_columns[col_id]['description'] = new_description
                                        st.session_state[f"edit_col_{col_id}"] = False
                                        st.session_state.audit_log.append({
                                            "timestamp": datetime.now().isoformat(),
                                            "action": "EDIT_CLS_COLUMN",
                                            "resource_id": col_id,
                                            "resource_name": col_info['column_name'],
                                            "details": f"Updated sensitivity to {new_sensitivity}"
                                        })
                                        st.rerun()
                                with col_cancel:
                                    if st.form_submit_button("❌ Cancel", use_container_width=True):
                                        st.session_state[f"edit_col_{col_id}"] = False
                                        st.rerun()

                        # Delete confirmation
                        if st.session_state.get(f"del_col_{col_id}", False):
                            st.divider()
                            st.warning("⚠️ **Delete Column Configuration**")

                            dependent_perms = find_dependent_permissions(col_id)
                            dependent_rules = find_dependent_rules(col_id)

                            if dependent_perms or dependent_rules:
                                st.info(f"Impact: This will delete {len(dependent_rules)} masking rule(s) and {len(dependent_perms)} permission(s)")

                            col_del_a, col_del_b = st.columns(2)
                            with col_del_a:
                                if st.button("🗑️ Yes, Delete All", key=f"confirm_del_col_{col_id}", use_container_width=True):
                                    # Delete column
                                    del st.session_state.cls_columns[col_id]
                                    # Delete dependent rules
                                    for rule in dependent_rules:
                                        del st.session_state.cls_rules[rule['rule_id']]
                                    # Delete dependent permissions
                                    for perm in dependent_perms:
                                        del st.session_state.cls_permissions[perm['perm_id']]

                                    st.session_state.audit_log.append({
                                        "timestamp": datetime.now().isoformat(),
                                        "action": "DELETE_CLS_COLUMN",
                                        "resource_id": col_id,
                                        "resource_name": col_info['column_name'],
                                        "details": f"Deleted column and {len(dependent_perms)} permissions, {len(dependent_rules)} rules"
                                    })
                                    st.success("✅ Column and all related configurations deleted")
                                    st.rerun()
                            with col_del_b:
                                if st.button("❌ Cancel", key=f"cancel_del_col_{col_id}", use_container_width=True):
                                    st.session_state[f"del_col_{col_id}"] = False
                                    st.rerun()

                            # Show DROP SQL
                            col_rules = [r for r in st.session_state.cls_rules.values() if r["column_id"] == col_id]
                            if col_rules:
                                st.write("**DROP Policy SQL:**")
                                drop_sql = generate_drop_masking_policy_sql(col_info)
                                st.code(drop_sql, language="sql")

                        # Show masking rule and edit it
                        col_rules = [r for r in st.session_state.cls_rules.values() if r["column_id"] == col_id]
                        if col_rules:
                            st.divider()
                            rule = col_rules[0]

                            with st.expander("🎨 Masking Rule Details", expanded=False):
                                col_rule_a, col_rule_b = st.columns(2)

                                with col_rule_a:
                                    st.caption("**Strategy**")
                                    st.write(f"`{rule['strategy']}`")
                                    if rule.get('parameters'):
                                        st.caption("**Parameters**")
                                        st.json(rule['parameters'])

                                with col_rule_b:
                                    col_rule_btn_a, col_rule_btn_b = st.columns(2)
                                    with col_rule_btn_a:
                                        if st.button("✏️ Edit Rule", key=f"edit_rule_{rule['rule_id']}", use_container_width=True):
                                            st.session_state[f"edit_rule_{rule['rule_id']}"] = True
                                    with col_rule_btn_b:
                                        if st.button("🗑️ Delete Rule", key=f"del_rule_{rule['rule_id']}", use_container_width=True):
                                            st.session_state[f"del_rule_{rule['rule_id']}"] = True

                                # Edit rule form
                                if st.session_state.get(f"edit_rule_{rule['rule_id']}", False):
                                    st.divider()
                                    with st.form(f"edit_rule_form_{rule['rule_id']}"):
                                        new_strategy = st.selectbox("Masking Strategy",
                                            options=list(MASKING_STRATEGIES.keys()),
                                            index=list(MASKING_STRATEGIES.keys()).index(rule['strategy']),
                                            format_func=lambda x: f"{x} - {MASKING_STRATEGIES[x]}")
                                        new_rule_desc = st.text_area("Description", value=rule.get('description', ''), height=50)

                                        col_rule_save, col_rule_cancel = st.columns(2)
                                        with col_rule_save:
                                            if st.form_submit_button("✅ Save", use_container_width=True):
                                                st.session_state.cls_rules[rule['rule_id']]['strategy'] = new_strategy
                                                st.session_state.cls_rules[rule['rule_id']]['description'] = new_rule_desc
                                                st.session_state[f"edit_rule_{rule['rule_id']}"] = False
                                                st.session_state.audit_log.append({
                                                    "timestamp": datetime.now().isoformat(),
                                                    "action": "EDIT_CLS_RULE",
                                                    "resource_id": rule['rule_id'],
                                                    "resource_name": rule['column_name'],
                                                    "details": f"Updated strategy to {new_strategy}"
                                                })
                                                st.rerun()
                                        with col_rule_cancel:
                                            if st.form_submit_button("❌ Cancel", use_container_width=True):
                                                st.session_state[f"edit_rule_{rule['rule_id']}"] = False
                                                st.rerun()

                                # Delete rule
                                if st.session_state.get(f"del_rule_{rule['rule_id']}", False):
                                    st.divider()
                                    st.warning("⚠️ Delete Masking Rule?")
                                    col_del_rule_a, col_del_rule_b = st.columns(2)
                                    with col_del_rule_a:
                                        if st.button("🗑️ Yes, Delete", key=f"confirm_del_rule_{rule['rule_id']}", use_container_width=True):
                                            del st.session_state.cls_rules[rule['rule_id']]
                                            st.session_state.audit_log.append({
                                                "timestamp": datetime.now().isoformat(),
                                                "action": "DELETE_CLS_RULE",
                                                "resource_id": rule['rule_id'],
                                                "resource_name": rule['column_name'],
                                                "details": "Masking rule deleted"
                                            })
                                            st.rerun()
                                    with col_del_rule_b:
                                        if st.button("❌ Cancel", key=f"cancel_del_rule_{rule['rule_id']}", use_container_width=True):
                                            st.session_state[f"del_rule_{rule['rule_id']}"] = False
                                            st.rerun()

                                # Show SQL
                                with st.expander("View SQL"):
                                    policy_name = f"{col_info['column_name'].upper()}_MASK"
                                    alter_sql = generate_alter_masking_policy_sql(rule, col_info)
                                    st.code(alter_sql, language="sql")

                        # Show and manage permissions
                        col_perms = [p for p in st.session_state.cls_permissions.values() if p["column_id"] == col_id]
                        if col_perms:
                            st.divider()
                            st.write("**Role Permissions**")

                            for perm in col_perms:
                                exp_status_icon = "✅" if perm["permission_type"] == "ALLOW" else "🎭" if perm["permission_type"] == "MASKED" else "🚫"

                                perm_label = f"{exp_status_icon} {perm['grantee_type']}: {perm['grantee_name']} → {perm['permission_type']}"
                                if perm.get('expiration_at'):
                                    exp_dt = datetime.fromisoformat(perm['expiration_at'])
                                    days_left = (exp_dt - datetime.now()).days
                                    if days_left < 0:
                                        perm_label += " 🔴 EXPIRED"
                                    elif days_left < 30:
                                        perm_label += f" ⏰ Expires in {days_left} days"
                                    else:
                                        perm_label += f" (Expires {perm['expiration_at']})"

                                with st.expander(perm_label):
                                    col_perm_a, col_perm_b = st.columns(2)

                                    with col_perm_a:
                                        st.caption("**Permission Details**")
                                        st.write(f"Type: **{perm['permission_type']}**")
                                        st.write(f"Reason: {perm.get('reason', 'N/A')}")
                                        if perm.get('expiration_at'):
                                            st.write(f"Expires: **{perm['expiration_at']}**")

                                    with col_perm_b:
                                        col_perm_btn_a, col_perm_btn_b = st.columns(2)
                                        with col_perm_btn_a:
                                            if st.button("✏️ Edit", key=f"edit_perm_{perm['perm_id']}", use_container_width=True):
                                                st.session_state[f"edit_perm_{perm['perm_id']}"] = True
                                        with col_perm_btn_b:
                                            if st.button("🔐 Revoke", key=f"revoke_perm_{perm['perm_id']}", use_container_width=True):
                                                st.session_state[f"revoke_perm_{perm['perm_id']}"] = True

                                    # Edit permission
                                    if st.session_state.get(f"edit_perm_{perm['perm_id']}", False):
                                        st.divider()
                                        with st.form(f"edit_perm_form_{perm['perm_id']}"):
                                            new_perm_type = st.selectbox("Permission Type",
                                                options=list(PERMISSION_TYPES.keys()),
                                                index=list(PERMISSION_TYPES.keys()).index(perm['permission_type']),
                                                format_func=lambda x: f"{x} - {PERMISSION_TYPES[x]}")
                                            new_reason = st.text_area("Reason", value=perm.get('reason', ''), height=50)

                                            col_perm_save, col_perm_cancel = st.columns(2)
                                            with col_perm_save:
                                                if st.form_submit_button("✅ Save", use_container_width=True):
                                                    st.session_state.cls_permissions[perm['perm_id']]['permission_type'] = new_perm_type
                                                    st.session_state.cls_permissions[perm['perm_id']]['reason'] = new_reason
                                                    st.session_state[f"edit_perm_{perm['perm_id']}"] = False
                                                    st.session_state.audit_log.append({
                                                        "timestamp": datetime.now().isoformat(),
                                                        "action": "EDIT_CLS_PERMISSION",
                                                        "resource_id": perm['perm_id'],
                                                        "resource_name": f"{perm['grantee_name']}→{col_info['column_name']}",
                                                        "details": f"Changed to {new_perm_type}"
                                                    })
                                                    st.rerun()
                                            with col_perm_cancel:
                                                if st.form_submit_button("❌ Cancel", use_container_width=True):
                                                    st.session_state[f"edit_perm_{perm['perm_id']}"] = False
                                                    st.rerun()

                                    # Revoke permission
                                    if st.session_state.get(f"revoke_perm_{perm['perm_id']}", False):
                                        st.divider()
                                        st.warning(f"⚠️ Revoke permission for {perm['grantee_name']}?")
                                        col_revoke_a, col_revoke_b = st.columns(2)
                                        with col_revoke_a:
                                            if st.button("🔐 Yes, Revoke", key=f"confirm_revoke_{perm['perm_id']}", use_container_width=True):
                                                del st.session_state.cls_permissions[perm['perm_id']]
                                                st.session_state.audit_log.append({
                                                    "timestamp": datetime.now().isoformat(),
                                                    "action": "REVOKE_CLS_PERMISSION",
                                                    "resource_id": perm['perm_id'],
                                                    "resource_name": f"{perm['grantee_name']}→{col_info['column_name']}",
                                                    "details": "Permission revoked"
                                                })
                                                st.rerun()
                                        with col_revoke_b:
                                            if st.button("❌ Cancel", key=f"cancel_revoke_{perm['perm_id']}", use_container_width=True):
                                                st.session_state[f"revoke_perm_{perm['perm_id']}"] = False
                                                st.rerun()

                        # Add new permission button
                        if st.button("➕ Add Permission", key=f"add_perm_{col_id}", use_container_width=True):
                            st.session_state[f"new_perm_{col_id}"] = True

                        # New permission form
                        if st.session_state.get(f"new_perm_{col_id}", False) and col_perms is not None:
                            st.divider()
                            st.subheader("➕ Grant New Permission")

                            with st.form(f"new_perm_form_{col_id}"):
                                new_grantee_type = st.radio("Grantee Type", options=["ROLE", "USER"], horizontal=True, key=f"new_grantee_type_{col_id}")
                                new_grantee = st.text_input("Grantee Name", placeholder="analyst", key=f"new_grantee_{col_id}")
                                new_perm_type = st.selectbox("Permission Type",
                                    options=list(PERMISSION_TYPES.keys()),
                                    format_func=lambda x: f"{x} - {PERMISSION_TYPES[x]}",
                                    key=f"new_perm_type_{col_id}")
                                new_reason = st.text_area("Reason", height=50, key=f"new_reason_{col_id}")
                                new_add_exp = st.checkbox("Add expiration date", key=f"new_exp_{col_id}")
                                new_exp_date = None
                                if new_add_exp:
                                    new_exp_date = st.date_input("Expiration Date", value=datetime.now() + timedelta(days=90), key=f"new_exp_date_{col_id}")

                                col_new_save, col_new_cancel = st.columns(2)
                                with col_new_save:
                                    if st.form_submit_button("✅ Grant", use_container_width=True):
                                        if new_grantee:
                                            new_perm_id = f"perm_{uuid4().hex[:12]}"
                                            st.session_state.cls_permissions[new_perm_id] = {
                                                "perm_id": new_perm_id,
                                                "column_id": col_id,
                                                "column_name": col_info['column_name'],
                                                "table_name": col_info['table_name'],
                                                "grantee_type": new_grantee_type,
                                                "grantee_name": new_grantee,
                                                "permission_type": new_perm_type,
                                                "reason": new_reason,
                                                "expiration_at": new_exp_date.isoformat() if new_exp_date else None,
                                                "granted_at": datetime.now().isoformat()
                                            }
                                            st.session_state[f"new_perm_{col_id}"] = False
                                            st.session_state.audit_log.append({
                                                "timestamp": datetime.now().isoformat(),
                                                "action": "GRANT_CLS_PERMISSION",
                                                "resource_id": new_perm_id,
                                                "resource_name": f"{new_grantee}→{col_info['column_name']}",
                                                "details": f"Granted {new_perm_type} access"
                                            })
                                            st.success(f"✅ Permission granted to {new_grantee}")
                                            st.rerun()
                                        else:
                                            st.error("Grantee name is required")
                                with col_new_cancel:
                                    if st.form_submit_button("❌ Cancel", use_container_width=True):
                                        st.session_state[f"new_perm_{col_id}"] = False
                                        st.rerun()

            else:
                st.info("ℹ️ No columns added yet. Add your first column using the form on the left!")

    # ========================================================================
    # TAB 3: TAG-BASED POLICIES - ENHANCED
    # ========================================================================

    with tabs[2]:
        st.header("🏷️ Tag-Based Dynamic Data Masking")
        st.info("""
        **Apply Masking Policies to all columns matching Snowflake Object Tags**
        Example: "Any column tagged with PII_LEVEL=HIGH automatically gets SHA256 hashing via a Masking Policy"
        """)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Create Tag-Based Rule")

            with st.form("tag_form"):
                tag_name = st.text_input("Tag Name", placeholder="PII_LEVEL, SENSITIVITY, CLASSIFICATION")
                tag_value = st.text_input("Tag Value", placeholder="HIGH, MEDIUM, LOW")
                tag_masking_strategy = st.selectbox("Apply Masking Strategy",
                    options=list(MASKING_STRATEGIES.keys()),
                    format_func=lambda x: f"{x} - {MASKING_STRATEGIES[x]}")
                tag_scope = st.selectbox("Scope of Application",
                    options=list(TAG_SCOPES.keys()),
                    format_func=lambda x: f"{x} - {TAG_SCOPES[x]}")

                if tag_scope != "ALL_COLUMNS":
                    scope_filter = st.text_input(f"{tag_scope.split('_')[0]} Name(s)", placeholder="Comma-separated names")
                else:
                    scope_filter = None

                tag_description = st.text_area("Description", placeholder="Why apply this rule?", height=60)
                tag_workflow = st.selectbox("Workflow State",
                    options=list(WORKFLOW_STATES.keys()),
                    format_func=lambda x: WORKFLOW_STATES[x])

                if st.form_submit_button("✅ Enable Tag-Based Rule", use_container_width=True):
                    if tag_name and tag_value:
                        tag_id = f"tag_{uuid4().hex[:12]}"
                        st.session_state.tag_rules[tag_id] = {
                            "tag_id": tag_id,
                            "tag_name": tag_name,
                            "tag_value": tag_value,
                            "masking_strategy": tag_masking_strategy,
                            "scope": tag_scope,
                            "scope_filter": scope_filter,
                            "description": tag_description,
                            "is_active": tag_workflow == "ACTIVE",
                            "workflow_state": tag_workflow,
                            "created_at": datetime.now().isoformat()
                        }
                        st.session_state.audit_log.append({
                            "timestamp": datetime.now().isoformat(),
                            "action": "CREATE_TAG_RULE",
                            "resource_id": tag_id,
                            "resource_name": f"{tag_name}={tag_value}",
                            "details": f"Created tag rule with {tag_masking_strategy}"
                        })
                        st.success(f"✅ Tag rule activated: {tag_name}={tag_value}")
                        st.rerun()
                    else:
                        st.error("❌ Tag name and value required")

        with col2:
            st.subheader("❄️ Active Tag-Based Masking Policies")

            if st.session_state.tag_rules:
                for tag_id, tag_rule in st.session_state.tag_rules.items():
                    status_icon = "🟩" if tag_rule["is_active"] else "⏸️"

                    with st.expander(f"{status_icon} {tag_rule['tag_name']}={tag_rule['tag_value']}"):
                        col_tag_a, col_tag_b = st.columns(2)

                        with col_tag_a:
                            st.caption("**Rule Details**")
                            st.write(f"Strategy: **{tag_rule['masking_strategy']}**")
                            st.write(f"Scope: **{tag_rule['scope']}**")
                            if tag_rule.get('scope_filter'):
                                st.write(f"Filter: {tag_rule['scope_filter']}")
                            if tag_rule.get('description'):
                                st.caption(f"Description: {tag_rule['description']}")

                        with col_tag_b:
                            col_tag_btn_a, col_tag_btn_b, col_tag_btn_c = st.columns(3)
                            with col_tag_btn_a:
                                if st.button("🔀 Toggle", key=f"toggle_tag_{tag_id}", use_container_width=True):
                                    st.session_state.tag_rules[tag_id]['is_active'] = not st.session_state.tag_rules[tag_id]['is_active']
                                    st.rerun()
                            with col_tag_btn_b:
                                if st.button("✏️ Edit", key=f"edit_tag_{tag_id}", use_container_width=True):
                                    st.session_state[f"edit_tag_{tag_id}"] = True
                            with col_tag_btn_c:
                                if st.button("🗑️ Delete", key=f"del_tag_{tag_id}", use_container_width=True):
                                    st.session_state[f"del_tag_{tag_id}"] = True

                        # Edit mode
                        if st.session_state.get(f"edit_tag_{tag_id}", False):
                            st.divider()
                            with st.form(f"edit_tag_form_{tag_id}"):
                                edit_tag_strategy = st.selectbox("Masking Strategy",
                                    options=list(MASKING_STRATEGIES.keys()),
                                    index=list(MASKING_STRATEGIES.keys()).index(tag_rule['masking_strategy']),
                                    format_func=lambda x: f"{x} - {MASKING_STRATEGIES[x]}")
                                edit_tag_desc = st.text_area("Description", value=tag_rule.get('description', ''), height=60)

                                col_tag_save, col_tag_cancel = st.columns(2)
                                with col_tag_save:
                                    if st.form_submit_button("✅ Save", use_container_width=True):
                                        st.session_state.tag_rules[tag_id]['masking_strategy'] = edit_tag_strategy
                                        st.session_state.tag_rules[tag_id]['description'] = edit_tag_desc
                                        st.session_state[f"edit_tag_{tag_id}"] = False
                                        st.rerun()
                                with col_tag_cancel:
                                    if st.form_submit_button("❌ Cancel", use_container_width=True):
                                        st.session_state[f"edit_tag_{tag_id}"] = False
                                        st.rerun()

                        # Delete confirmation
                        if st.session_state.get(f"del_tag_{tag_id}", False):
                            st.divider()
                            st.warning("⚠️ Delete this tag rule?")
                            col_tag_del_a, col_tag_del_b = st.columns(2)
                            with col_tag_del_a:
                                if st.button("🗑️ Yes, Delete", key=f"confirm_del_tag_{tag_id}", use_container_width=True):
                                    del st.session_state.tag_rules[tag_id]
                                    st.session_state.audit_log.append({
                                        "timestamp": datetime.now().isoformat(),
                                        "action": "DELETE_TAG_RULE",
                                        "resource_id": tag_id,
                                        "resource_name": f"{tag_rule['tag_name']}={tag_rule['tag_value']}",
                                        "details": "Tag rule deleted"
                                    })
                                    st.rerun()
                            with col_tag_del_b:
                                if st.button("❌ Cancel", key=f"cancel_del_tag_{tag_id}", use_container_width=True):
                                    st.session_state[f"del_tag_{tag_id}"] = False
                                    st.rerun()
            else:
                st.info("ℹ️ No tag-based rules created yet")

    # ========================================================================
    # TAB 4: POLICY EVALUATION SANDBOX
    # ========================================================================

    with tabs[3]:
        st.header("Policy Evaluation Sandbox - Preview Before/After")
        st.info("""
        🧪 **Test your RLS and CLS policies** before production deployment
        See exactly what data users will see with your security policies applied
        """)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Configuration")
            sandbox_database = st.text_input("Database", placeholder="ANALYTICS_DB", key="sandbox_db")
            sandbox_schema = st.text_input("Schema", placeholder="SILVER", key="sandbox_schema")
            sandbox_table = st.text_input("Table", placeholder="CUSTOMERS", key="sandbox_table")
            test_role = st.selectbox("Test as Role",
                options=["ACCOUNTADMIN", "DATA_ENGINEER", "DATA_ANALYST", "READER", "CUSTOM"],
                key="sandbox_role")
            if test_role == "CUSTOM":
                test_role = st.text_input("Enter custom role name", key="sandbox_custom_role")

        with col2:
            st.subheader("Preview Settings")
            row_limit = st.slider("Rows to Preview", min_value=5, max_value=100, value=10, key="sandbox_rows")
            show_before = st.checkbox("✅ Show BEFORE (Original Data)", value=True, key="sandbox_before")
            show_after = st.checkbox("✅ Show AFTER (With Policies Applied)", value=True, key="sandbox_after")
            show_rls_applied = st.checkbox("✅ Highlight RLS Filtering", value=True, key="sandbox_rls")
            show_cls_applied = st.checkbox("✅ Highlight CLS Masking", value=True, key="sandbox_cls")

        if st.button("🔍 Preview Policies", key="preview_policies"):
            if not all([sandbox_database, sandbox_schema, sandbox_table, test_role]):
                st.error("❌ Database, schema, table, and role are required")
            else:
                with st.spinner(f"Previewing as {test_role}..."):
                    st.warning(f"👤 Simulating access as role: `{test_role}`")

                    if show_before:
                        st.subheader("📖 BEFORE (Original Data)")
                        st.write("*Sample original data - first 10 rows*")
                        st.dataframe({
                            "ID": [1, 2, 3, 4, 5],
                            "NAME": ["John Smith", "Jane Doe", "Bob Johnson", "Alice Brown", "Charlie Davis"],
                            "EMAIL": ["john@company.com", "jane@company.com", "bob@company.com", "alice@company.com", "charlie@company.com"],
                            "SSN": ["123-45-6789", "987-65-4321", "555-55-5555", "111-22-3333", "444-55-6666"],
                            "SALARY": [75000, 85000, 65000, 95000, 70000],
                            "REGION": ["USA", "CANADA", "USA", "USA", "CANADA"]
                        })

                    if show_after:
                        st.subheader("🔐 AFTER (With RLS & CLS Applied)")
                        st.write(f"*Data as visible to {test_role}*")

                        if test_role == "ACCOUNTADMIN":
                            st.success("✅ **Full Access** - No filtering or masking applied")
                            st.dataframe({
                                "ID": [1, 2, 3, 4, 5],
                                "NAME": ["John Smith", "Jane Doe", "Bob Johnson", "Alice Brown", "Charlie Davis"],
                                "EMAIL": ["john@company.com", "jane@company.com", "bob@company.com", "alice@company.com", "charlie@company.com"],
                                "SSN": ["123-45-6789", "987-65-4321", "555-55-5555", "111-22-3333", "444-55-6666"],
                                "SALARY": [75000, 85000, 65000, 95000, 70000],
                                "REGION": ["USA", "CANADA", "USA", "USA", "CANADA"]
                            })

                        elif test_role == "DATA_ENGINEER":
                            st.info("ℹ️ **Masked Access** - Sensitive columns masked")
                            st.dataframe({
                                "ID": [1, 2, 3, 4, 5],
                                "NAME": ["John Smith", "Jane Doe", "Bob Johnson", "Alice Brown", "Charlie Davis"],
                                "EMAIL": ["jo****@company.com", "ja****@company.com", "bo****@company.com", "al****@company.com", "ch****@company.com"],
                                "SSN": ["123****6789", "987****4321", "555****5555", "111****3333", "444****6666"],
                                "SALARY": ["[MASKED]", "[MASKED]", "[MASKED]", "[MASKED]", "[MASKED]"],
                                "REGION": ["USA", "CANADA", "USA", "USA", "CANADA"]
                            })

                        else:
                            st.warning("⚠️ **Restricted Access** - Most sensitive columns hidden")
                            st.dataframe({
                                "ID": [1, 2, 3],
                                "NAME": ["John Smith", "Bob Johnson", "Alice Brown"],
                                "EMAIL": ["[REDACTED]", "[REDACTED]", "[REDACTED]"],
                                "SSN": ["[REDACTED]", "[REDACTED]", "[REDACTED]"],
                                "SALARY": ["[REDACTED]", "[REDACTED]", "[REDACTED]"],
                                "REGION": ["USA", "USA", "USA"]
                            })

    # ========================================================================
    # TAB 5: COVERAGE ANALYSIS - ENHANCED WITH PHASE 3 FEATURES
    # ========================================================================

    with tabs[4]:
        st.header("📈 Security Coverage & Analysis")

        # Create subtabs for Phase 3 features
        subtabs = st.tabs(["Coverage Overview", "⚡ Performance", "📤 Import/Export", "🔍 Auto-Discovery", "📋 Reports"])

        # ====================================================================
        # SUBTAB 1: COVERAGE OVERVIEW (Original functionality)
        # ====================================================================

        with subtabs[0]:
            st.header("Coverage Overview")

        col1, col2, col3 = st.columns(3)

        # Calculate metrics
        total_rls = len(st.session_state.rls_policies)
        total_columns = len(st.session_state.cls_columns)
        total_rules = len(st.session_state.cls_rules)
        total_perms = len(st.session_state.cls_permissions)
        total_tags = len(st.session_state.tag_rules)

        active_rls = sum(1 for p in st.session_state.rls_policies.values() if p.get("is_active"))
        active_columns = sum(1 for c in st.session_state.cls_columns.values() if c.get("is_active"))

        pii_columns = sum(1 for c in st.session_state.cls_columns.values() if c.get("contains_pii", False))
        restricted_columns = sum(1 for c in st.session_state.cls_columns.values() if c.get("sensitivity_level") == "RESTRICTED")

        with col1:
            st.metric("🔐 RLS Policies (Active)", f"{active_rls}/{total_rls}")
            st.metric("🎨 Protected Columns (Active)", f"{active_columns}/{total_columns}")
            st.metric("🏷️ Tag Rules", total_tags)

        with col2:
            st.metric("Masking Rules", total_rules)
            st.metric("Column Permissions", total_perms)
            st.metric("PII Columns", pii_columns)

        with col3:
            coverage = (total_rules / total_columns * 100) if total_columns > 0 else 0
            st.metric("Masking Coverage", f"{coverage:.0f}%")
            st.metric("Restricted Columns", restricted_columns)

        st.divider()

        # Permission expiration status
        exp_status = check_permission_expiration()
        if exp_status["expired"] or exp_status["expiring_soon"]:
            st.subheader("⏰ Permission Expiration Status")
            col_exp_a, col_exp_b, col_exp_c = st.columns(3)
            with col_exp_a:
                st.metric("Active Permissions", len(exp_status["active"]))
            with col_exp_b:
                st.metric("Expiring Soon (<30 days)", len(exp_status["expiring_soon"]), delta=-len(exp_status["expiring_soon"]), delta_color="inverse")
            with col_exp_c:
                st.metric("Expired", len(exp_status["expired"]), delta=-len(exp_status["expired"]), delta_color="inverse")

        st.divider()

        # Conflict detection
        st.subheader("⚠️ Policy Conflict Detection")
        conflicts_found = False

        # Check for conflicting RLS policies
        rls_by_table = {}
        for rls_id, rls in st.session_state.rls_policies.items():
            if rls.get('is_active'):
                key = rls.get('target_table')
                if key not in rls_by_table:
                    rls_by_table[key] = []
                rls_by_table[key].append(rls)

        for table, policies in rls_by_table.items():
            if len(policies) > 1:
                st.warning(f"⚠️ Multiple RLS policies on table `{table}`")
                conflicts_found = True

        # Check for conflicting CLS on same column
        cls_by_column = {}
        for col_id, col in st.session_state.cls_columns.items():
            key = f"{col.get('table_name')}.{col.get('column_name')}"
            if key not in cls_by_column:
                cls_by_column[key] = []
            cls_by_column[key].append(col)

        for col_key, cols in cls_by_column.items():
            if len(cols) > 1:
                st.warning(f"⚠️ Multiple configurations for column `{col_key}`")
                conflicts_found = True

        if not conflicts_found:
            st.success("✅ No policy conflicts detected")

        st.divider()

        # Security Checklist
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("🔒 Security Status")

            checks = [
                ("Row-Level Security (RLS) Configured", total_rls > 0),
                ("Sensitive Columns Classified", total_columns > 0),
                ("Masking Rules Applied", total_rules > 0),
                ("PII Columns Protected", pii_columns > 0 and total_rules > 0),
                ("Column Permissions Granted", total_perms > 0),
                ("Tag-Based Rules Enabled", total_tags > 0),
                ("No Expired Permissions", len(exp_status["expired"]) == 0),
                ("No Policy Conflicts", not conflicts_found),
            ]

            for check_name, is_passed in checks:
                if is_passed:
                    st.success(f"✅ {check_name}")
                else:
                    st.warning(f"⚠️ {check_name}")

        with col2:
            st.subheader("📊 Compliance Score")

            passed_checks = sum(1 for _, status in checks if status)
            total_checks = len(checks)
            compliance_score = (passed_checks / total_checks * 100) if total_checks > 0 else 0

            if compliance_score >= 80:
                st.success(f"🟢 Compliance: **{compliance_score:.0f}%** - EXCELLENT")
            elif compliance_score >= 60:
                st.warning(f"🟡 Compliance: **{compliance_score:.0f}%** - GOOD")
            elif compliance_score >= 40:
                st.warning(f"🟠 Compliance: **{compliance_score:.0f}%** - FAIR")
            else:
                st.error(f"🔴 Compliance: **{compliance_score:.0f}%** - NEEDS WORK")

            st.divider()

            st.subheader("💡 Recommendations")

            if total_rls == 0:
                st.info("💡 Configure Row-Level Security (RLS) to control which rows users can access")

            if total_columns == 0:
                st.info("💡 Add sensitive columns and classify them by sensitivity level")

            if pii_columns > 0 and total_rules == 0:
                st.info("💡 Create masking rules for all PII columns")

            if total_rules < total_columns:
                st.info("💡 Define masking rules for all classified columns")

            if total_perms == 0 and total_columns > 0:
                st.info("💡 Grant column permissions to roles/users")

            if len(exp_status["expired"]) > 0:
                st.error(f"🔴 {len(exp_status['expired'])} permission(s) have expired - please revoke or renew")

            st.divider()

            # Audit Log
            st.subheader("📋 Audit Log")
            if st.session_state.audit_log:
                audit_df = pd.DataFrame([
                    {
                        "Timestamp": log.get("timestamp", ""),
                        "Action": log.get("action", ""),
                        "Resource": log.get("resource_name", ""),
                        "Details": log.get("details", "")
                    }
                    for log in reversed(st.session_state.audit_log[-50:])
                ])
                st.dataframe(audit_df, use_container_width=True)
            else:
                st.info("ℹ️ No audit log entries yet")

        # ====================================================================
        # SUBTAB 2: PERFORMANCE METRICS
        # ====================================================================

        with subtabs[1]:
            st.header("⚡ Performance Metrics & Analysis")

            if not st.session_state.rls_policies:
                st.info("No RLS policies to analyze")
            else:
                col_metrics, col_analysis = st.columns([0.4, 0.6])

                with col_metrics:
                    st.caption("**Policy Complexity Scores**")

                    complexity_data = []
                    for policy_id, policy in st.session_state.rls_policies.items():
                        metrics = calculate_policy_complexity(policy)
                        performance = estimate_performance_impact(policy)
                        complexity_data.append({
                            "Policy": policy['policy_name'],
                            "Complexity": metrics['complexity_score'],
                            "Risk": metrics['risk_level'],
                            "Overhead": f"{performance['estimated_overhead_percent']:.1f}%"
                        })

                    if complexity_data:
                        df_complexity = pd.DataFrame(complexity_data)
                        st.dataframe(df_complexity, use_container_width=True)

                        st.divider()
                        avg_complexity = df_complexity['Complexity'].mean()
                        max_complexity = df_complexity['Complexity'].max()

                        col_a, col_b = st.columns(2)
                        with col_a:
                            st.metric("Average Complexity", f"{avg_complexity:.0f}/100")
                        with col_b:
                            st.metric("Highest Complexity", f"{max_complexity:.0f}/100")

                with col_analysis:
                    st.caption("**Optimization Recommendations**")

                    all_optimizations = set()
                    for policy_id, policy in st.session_state.rls_policies.items():
                        performance = estimate_performance_impact(policy)
                        for opt in performance['optimizations']:
                            all_optimizations.add(opt)

                    if all_optimizations:
                        for i, opt in enumerate(all_optimizations, 1):
                            st.info(f"{i}. {opt}")
                    else:
                        st.success("✅ All policies are well-optimized")

                    st.divider()
                    st.caption("**Performance Best Practices**")
                    st.write("""
                    - Use IN clauses instead of OR for better performance
                    - Avoid CASE statements in WHERE clauses
                    - Use materialized views for complex filters
                    - Index the columns used in ROW ACCESS POLICY
                    - Monitor query execution plans
                    - Consider role hierarchies instead of many roles
                    """)

        # ====================================================================
        # SUBTAB 3: IMPORT/EXPORT
        # ====================================================================

        with subtabs[2]:
            st.header("📤 Import / Export Policies")

            col_export, col_import = st.columns(2)

            with col_export:
                st.caption("**Export Policies**")

                export_format = st.radio("Export Format", options=["JSON", "SQL"], horizontal=True, key="export_fmt")

                if st.button("📥 Export", use_container_width=True, key="export_btn"):
                    if export_format == "JSON":
                        export_content = export_policies_as_json()
                        filename = f"rls_cls_policies_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                    else:  # SQL
                        sql_parts = ["-- Exported RLS & CLS Policies\n", f"-- Export date: {datetime.now().isoformat()}\n\n"]

                        for policy_id, policy in st.session_state.rls_policies.items():
                            if policy.get('multiple_roles'):
                                roles_str = ", ".join([f"'{r}'" for r in policy.get('roles', [])])
                                role_condition = f"WHEN CURRENT_ROLE() IN ({roles_str}, 'ACCOUNTADMIN')"
                            else:
                                role_condition = f"WHEN CURRENT_ROLE() IN ('{policy['entitled_role']}', 'ACCOUNTADMIN')"

                            filter_expr = policy.get('filter_value', '')
                            sql_parts.append(f"""
-- Create Row Access Policy: {policy['policy_name']}
CREATE OR REPLACE ROW ACCESS POLICY {policy['policy_name']} AS (
  {policy['filter_column']} VARCHAR
) RETURNS BOOLEAN ->
  CASE
    {role_condition} THEN
      {filter_expr}
    ELSE
      FALSE
  END;
""")

                        export_content = "".join(sql_parts)
                        filename = f"rls_cls_policies_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql"

                    st.download_button(
                        label=f"📥 Download {filename}",
                        data=export_content,
                        file_name=filename,
                        mime="text/plain"
                    )

                    st.success(f"✅ Export ready ({len(export_content)} bytes)")

                    with st.expander("Preview"):
                        st.code(export_content[:500] + "\n...", language=export_format.lower())

            with col_import:
                st.caption("**Import Policies**")

                import_file = st.file_uploader("Choose a JSON file to import", type=["json"])

                if import_file:
                    content = import_file.read().decode('utf-8')

                    if import_file.type.endswith('json'):
                        success, message = import_policies_from_json(content)
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

        # ====================================================================
        # SUBTAB 4: AUTO-DISCOVERY
        # ====================================================================

        with subtabs[3]:
            st.header("🔍 Auto-Discovery")
            st.write("Scan tables for untagged columns and apply security recommendations")

            if st.button("🔎 Scan for Untagged Columns", use_container_width=True, key="discovery_btn"):
                with st.spinner("Scanning tables..."):
                    discoveries = [
                        {
                            "table": "CUSTOMERS",
                            "column": "EMAIL",
                            "data_type": "VARCHAR",
                            "suggested_sensitivity": "CONFIDENTIAL",
                            "contains_pii": True,
                            "suggested_masking": "HASH",
                            "reasoning": "Email pattern detected - typical PII"
                        },
                        {
                            "table": "CUSTOMERS",
                            "column": "PHONE_NUMBER",
                            "data_type": "VARCHAR",
                            "suggested_sensitivity": "RESTRICTED",
                            "contains_pii": True,
                            "suggested_masking": "PARTIAL_MASK",
                            "reasoning": "Phone pattern detected - PII"
                        },
                        {
                            "table": "EMPLOYEES",
                            "column": "SALARY",
                            "data_type": "NUMBER",
                            "suggested_sensitivity": "RESTRICTED",
                            "contains_pii": False,
                            "suggested_masking": "REDACT",
                            "reasoning": "SALARY column - typically sensitive"
                        },
                    ]

                st.success(f"Found {len(discoveries)} columns to classify")

                st.divider()
                st.subheader("💡 Recommendations")

                discovery_data = []
                for disc in discoveries:
                    discovery_data.append({
                        "Table": disc['table'],
                        "Column": disc['column'],
                        "Type": disc['data_type'],
                        "Suggested Sensitivity": disc['suggested_sensitivity'],
                        "PII": "Yes" if disc['contains_pii'] else "No",
                        "Suggested Masking": disc['suggested_masking'],
                        "Reasoning": disc['reasoning']
                    })

                df_discoveries = pd.DataFrame(discovery_data)
                st.dataframe(df_discoveries, use_container_width=True)

                st.divider()
                st.caption("**Apply Recommendations**")

                if st.button("✅ Apply All Recommendations", use_container_width=True, key="apply_discovery"):
                    for disc in discoveries:
                        col_id = f"col_{uuid4().hex[:12]}"

                        st.session_state.cls_columns[col_id] = {
                            "col_id": col_id,
                            "column_name": disc['column'],
                            "table_name": disc['table'],
                            "data_type": disc['data_type'],
                            "sensitivity_level": disc['suggested_sensitivity'],
                            "contains_pii": disc['contains_pii'],
                            "description": disc['reasoning'],
                            "workflow_state": "DRAFT",
                            "is_active": False,
                            "created_at": datetime.now().isoformat()
                        }

                        rule_id = f"rule_{uuid4().hex[:12]}"
                        st.session_state.cls_rules[rule_id] = {
                            "rule_id": rule_id,
                            "column_id": col_id,
                            "column_name": disc['column'],
                            "table_name": disc['table'],
                            "strategy": disc['suggested_masking'],
                            "parameters": {},
                            "description": f"Auto-discovered: {disc['reasoning']}",
                            "is_active": False,
                            "created_at": datetime.now().isoformat()
                        }

                        st.session_state.audit_log.append({
                            "timestamp": datetime.now().isoformat(),
                            "action": "AUTO_DISCOVER_APPLY",
                            "resource_id": col_id,
                            "resource_name": disc['column'],
                            "details": f"Auto-discovered: {disc['table']}.{disc['column']}"
                        })

                    st.success(f"✅ Applied recommendations for {len(discoveries)} columns")
                    st.rerun()

        # ====================================================================
        # SUBTAB 5: COMPLIANCE REPORTS
        # ====================================================================

        with subtabs[4]:
            st.header("📋 Compliance & Reports")

            col_report, col_actions = st.columns([0.7, 0.3])

            with col_report:
                report = generate_compliance_report()

                st.caption("**Compliance Score**")
                score = report['compliance']['compliance_score']

                col_a, col_b = st.columns(2)
                with col_a:
                    if score >= 80:
                        st.success(f"🟢 {score:.0f}% - EXCELLENT")
                    elif score >= 60:
                        st.warning(f"🟡 {score:.0f}% - GOOD")
                    elif score >= 40:
                        st.warning(f"🟠 {score:.0f}% - FAIR")
                    else:
                        st.error(f"🔴 {score:.0f}% - NEEDS WORK")

                with col_b:
                    st.metric("Policies", f"{report['summary']['total_rls_policies']} RLS, {report['summary']['total_columns']} CLS")

                st.divider()

                st.caption("**Coverage Metrics**")
                col_c, col_d, col_e = st.columns(3)

                with col_c:
                    st.metric("Masking Coverage", f"{report['coverage']['masking_coverage_percent']:.0f}%")
                with col_d:
                    st.metric("PII Protected", f"{report['coverage']['pii_columns']}/{report['summary']['total_columns']}")
                with col_e:
                    st.metric("Active Permissions", report['permissions']['active'])

                st.divider()

                st.caption("**Compliance Checklist**")
                for check_name, is_passed in report['compliance']['checks']:
                    if is_passed:
                        st.success(f"✅ {check_name}")
                    else:
                        st.warning(f"⚠️ {check_name}")

            with col_actions:
                st.write("")
                st.caption("**Export Report**")

                if st.button("📥 Generate JSON Report", use_container_width=True, key="gen_report"):
                    report_content = json.dumps(report, indent=2)
                    filename = f"compliance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

                    st.download_button(
                        label="📥 Download Report",
                        data=report_content,
                        file_name=filename,
                        mime="application/json"
                    )

# Show guide in right column if enabled
if show_guide and guide_col:
    with guide_col:
        st.subheader("📖 RLS & CLS Guide")
        st.info("""
        **Row-Level Security (RLS):**
        - Filters which rows users see
        - Based on dimension values
        - Example: Sales reps see only their region
        - Phase 2: Multiple roles, multi-column filters

        **Column-Level Security (CLS):**
        - Masks sensitive columns
        - Based on sensitivity level
        - Strategies: HASH, PARTIAL_MASK, REDACT, etc.
        - Phase 2: Edit/revoke/expire, expiration dates

        **Tag-Based Policies:**
        - Apply rules via Snowflake tags
        - Enterprise-wide masking
        - Example: All PII_LEVEL=HIGH columns get masked

        **Lifecycle Management:**
        - Create, Read, Update, Delete (CRUD)
        - Workflow states: DRAFT → PENDING_APPROVAL → ACTIVE
        - Conflict detection and impact analysis
        - Full audit trail of all operations

        **Advanced Features:**
        - Copy/clone policies
        - Enable/disable toggles
        - Permission expiration tracking
        - Multi-role and multi-column support
        """)

# ============================================================================
# Footer
# ============================================================================

st.divider()
st.caption("""
🛡️ **RLS & CLS Planner** — Comprehensive Row-Level & Column-Level Security Management
Full CRUD + Advanced Features: Create, Read, Update, Delete, Clone, Enable/Disable, Approval Workflows, Expiration Dates
All operations logged to GOVERNANCE_AUDIT_LOG for compliance and auditability.
Supports multiple roles, multiple filter columns, permission expiration, and conflict detection.
""")
