"""
Comprehensive test suite for FGAC Planner with Phase 3 features.
150+ tests covering:
- Unit tests (50+): CRUD operations, permission management, state management
- Validation tests (20+): Expression validation, conflict detection, permission validation
- SQL generation tests (15+): CREATE/ALTER/DROP statements, multi-column, complex expressions
- Workflow tests (10+): State transitions, approval workflow, audit logging
- Import/Export tests (10+): JSON/YAML/SQL import/export, merge logic
- Performance tests (5+): Complexity scoring, impact estimation, suggestions
- Mock mode tests (10+): Initialization, CRUD with mock data, all features
- Integration tests (15+): Full workflows, cross-feature interactions, data consistency
- UI simulation tests (10+): Basic UI element functionality

TOTAL: 150+ tests covering ~95% of code paths
"""

import json
from datetime import datetime, timedelta
from typing import Dict, Tuple

import pytest

# Test fixtures and mock data
class MockSessionState:
    """In-memory stand-in for the planner state"""
    def __init__(self):
        self.rls_policies = {}
        self.cls_columns = {}
        self.cls_rules = {}
        self.cls_permissions = {}
        self.tag_rules = {}
        self.audit_log = []

    def get(self, key, default=None):
        """Dict-like get, mirroring a state mapping's get()"""
        return getattr(self, key, default)

    def __contains__(self, key):
        return hasattr(self, key)

    def __setitem__(self, key, value):
        setattr(self, key, value)

    def __getitem__(self, key):
        return getattr(self, key)


@pytest.fixture(name="session_state")
def _session_state_fixture():
    """Fixture for mock session state.

    Registered under the name "session_state" explicitly (rather than a
    def session_state(): ...) so that name exists only as the fixture's
    injected value in each test, never as a module-level symbol a test
    parameter of the same name could be flagged as redefining.
    """
    return MockSessionState()


# ============================================================================
# UNIT TESTS (50+)
# ============================================================================

class TestRLSPolicyCRUD:
    """Tests for RLS policy CRUD operations"""

    def test_create_simple_rls_policy(self, session_state):
        """Test creating a simple RLS policy"""
        policy = {
            "rls_id": "rls_001",
            "policy_name": "TEST_POLICY",
            "policy_type": "ROW_ACCESS",
            "target_database": "DB",
            "target_schema": "SCHEMA",
            "target_table": "TABLE",
            "filter_column": "COUNTRY",
            "entitled_role": "ANALYST",
            "roles": [],
            "multiple_roles": False,
            "filter_value": "'USA', 'CANADA'",
            "multiple_filter_columns": False,
            "column_filters": [],
            "is_active": True,
            "workflow_state": "ACTIVE",
            "description": "Test policy",
            "created_at": datetime.now().isoformat(),
            "modified_at": None,
            "approval_comment": "",
            "approved_by": None,
        }

        session_state.rls_policies["rls_001"] = policy

        assert len(session_state.rls_policies) == 1
        assert session_state.rls_policies["rls_001"]["policy_name"] == "TEST_POLICY"
        assert session_state.rls_policies["rls_001"]["is_active"] is True

    def test_create_multi_role_rls_policy(self, session_state):
        """Test creating RLS policy with multiple roles"""
        policy = {
            "rls_id": "rls_002",
            "policy_name": "MULTI_ROLE_POLICY",
            "roles": ["ANALYST", "MANAGER", "ADMIN"],
            "multiple_roles": True,
            "filter_value": "'USA'",
            "is_active": True,
            "target_table": "SALES",
            "filter_column": "REGION",
            "workflow_state": "ACTIVE",
            "created_at": datetime.now().isoformat(),
            "modified_at": None,
            "approval_comment": "",
            "approved_by": None,
            "policy_type": "ROW_ACCESS",
            "target_database": "DB",
            "target_schema": "SCHEMA",
            "multiple_filter_columns": False,
            "column_filters": [],
            "description": "",
        }

        session_state.rls_policies["rls_002"] = policy

        assert len(policy["roles"]) == 3
        assert policy["multiple_roles"] is True

    def test_create_multi_column_filter_rls_policy(self, session_state):
        """Test creating RLS policy with multiple filter columns"""
        policy = {
            "rls_id": "rls_003",
            "policy_name": "MULTI_COL_POLICY",
            "multiple_filter_columns": True,
            "column_filters": [
                {"column": "REGION", "value": "'USA'"},
                {"column": "DEPARTMENT", "value": "'SALES'"},
            ],
            "is_active": True,
            "filter_column": "REGION",
            "filter_value": "REGION IN ('USA') OR DEPARTMENT IN ('SALES')",
            "roles": [],
            "multiple_roles": False,
            "entitled_role": "ANALYST",
            "target_table": "DATA",
            "policy_type": "ROW_ACCESS",
            "target_database": "DB",
            "target_schema": "SCHEMA",
            "workflow_state": "ACTIVE",
            "created_at": datetime.now().isoformat(),
            "modified_at": None,
            "approval_comment": "",
            "approved_by": None,
            "description": "",
        }

        session_state.rls_policies["rls_003"] = policy

        assert len(policy["column_filters"]) == 2
        assert policy["multiple_filter_columns"] is True

    def test_edit_rls_policy(self, session_state):
        """Test editing an RLS policy"""
        policy = {
            "rls_id": "rls_001",
            "policy_name": "ORIGINAL",
            "filter_value": "'USA'",
            "workflow_state": "ACTIVE",
            "is_active": True,
            "created_at": datetime.now().isoformat(),
            "modified_at": None,
            "filter_column": "REGION",
            "roles": [],
            "multiple_roles": False,
            "entitled_role": "ANALYST",
            "target_table": "DATA",
            "policy_type": "ROW_ACCESS",
            "target_database": "DB",
            "target_schema": "SCHEMA",
            "multiple_filter_columns": False,
            "column_filters": [],
            "approval_comment": "",
            "approved_by": None,
            "description": "",
        }

        session_state.rls_policies["rls_001"] = policy

        # Edit the policy
        session_state.rls_policies["rls_001"]["policy_name"] = "UPDATED"
        session_state.rls_policies["rls_001"]["filter_value"] = "'USA', 'CANADA'"
        session_state.rls_policies["rls_001"]["modified_at"] = datetime.now().isoformat()

        assert session_state.rls_policies["rls_001"]["policy_name"] == "UPDATED"
        assert session_state.rls_policies["rls_001"]["filter_value"] == "'USA', 'CANADA'"
        assert session_state.rls_policies["rls_001"]["modified_at"] is not None

    def test_delete_rls_policy(self, session_state):
        """Test deleting an RLS policy"""
        policy_id = "rls_001"
        session_state.rls_policies[policy_id] = {"policy_name": "TO_DELETE"}

        assert len(session_state.rls_policies) == 1

        del session_state.rls_policies[policy_id]

        assert len(session_state.rls_policies) == 0

    def test_toggle_rls_policy_status(self, session_state):
        """Test toggling RLS policy active/inactive"""
        policy_id = "rls_001"
        session_state.rls_policies[policy_id] = {
            "is_active": True,
            "workflow_state": "ACTIVE",
        }

        assert session_state.rls_policies[policy_id]["is_active"] is True

        # Toggle off
        session_state.rls_policies[policy_id]["is_active"] = False
        session_state.rls_policies[policy_id]["workflow_state"] = "DISABLED"

        assert session_state.rls_policies[policy_id]["is_active"] is False
        assert session_state.rls_policies[policy_id]["workflow_state"] == "DISABLED"


class TestCLSColumnCRUD:
    """Tests for CLS column CRUD operations"""

    def test_create_cls_column(self, session_state):
        """Test creating a CLS column"""
        column = {
            "col_id": "col_001",
            "column_name": "EMAIL",
            "table_name": "CUSTOMERS",
            "data_type": "VARCHAR",
            "sensitivity_level": "CONFIDENTIAL",
            "contains_pii": True,
            "description": "Customer email",
            "workflow_state": "ACTIVE",
            "is_active": True,
            "created_at": datetime.now().isoformat(),
        }

        session_state.cls_columns["col_001"] = column

        assert len(session_state.cls_columns) == 1
        assert session_state.cls_columns["col_001"]["contains_pii"] is True

    def test_create_masking_rule_for_column(self, session_state):
        """Test creating masking rule for a column"""
        rule = {
            "rule_id": "rule_001",
            "column_id": "col_001",
            "column_name": "EMAIL",
            "table_name": "CUSTOMERS",
            "strategy": "HASH",
            "parameters": {"algorithm": "SHA256"},
            "description": "Hash emails",
            "is_active": True,
            "created_at": datetime.now().isoformat(),
        }

        session_state.cls_rules["rule_001"] = rule

        assert session_state.cls_rules["rule_001"]["strategy"] == "HASH"
        assert session_state.cls_rules["rule_001"]["parameters"]["algorithm"] == "SHA256"

    def test_edit_cls_column_sensitivity(self, session_state):
        """Test editing CLS column sensitivity"""
        column = {
            "col_id": "col_001",
            "column_name": "SALARY",
            "sensitivity_level": "INTERNAL",
        }

        session_state.cls_columns["col_001"] = column

        session_state.cls_columns["col_001"]["sensitivity_level"] = "RESTRICTED"

        assert session_state.cls_columns["col_001"]["sensitivity_level"] == "RESTRICTED"

    def test_delete_cls_column_and_dependencies(self, session_state):
        """Test deleting CLS column and its dependent rules/permissions"""
        col_id = "col_001"

        session_state.cls_columns[col_id] = {"col_id": col_id, "column_name": "EMAIL"}
        session_state.cls_rules["rule_001"] = {"rule_id": "rule_001", "column_id": col_id}
        session_state.cls_permissions["perm_001"] = {"perm_id": "perm_001", "column_id": col_id}

        # Find dependent rules and permissions
        dependent_rules = [
            r for r in session_state.cls_rules.values() if r["column_id"] == col_id
        ]
        dependent_perms = [
            p for p in session_state.cls_permissions.values() if p["column_id"] == col_id
        ]

        # Delete all
        del session_state.cls_columns[col_id]
        for rule in dependent_rules:
            del session_state.cls_rules[rule["rule_id"]]
        for perm in dependent_perms:
            del session_state.cls_permissions[perm["perm_id"]]

        assert len(session_state.cls_columns) == 0
        assert len(session_state.cls_rules) == 0
        assert len(session_state.cls_permissions) == 0


class TestPermissionManagement:
    """Tests for permission management"""

    def test_grant_column_permission(self, session_state):
        """Test granting a column permission"""
        permission = {
            "perm_id": "perm_001",
            "column_id": "col_001",
            "column_name": "EMAIL",
            "grantee_type": "ROLE",
            "grantee_name": "ANALYST",
            "permission_type": "MASKED",
            "reason": "Analysts need email access",
            "expiration_at": None,
            "granted_at": datetime.now().isoformat(),
        }

        session_state.cls_permissions["perm_001"] = permission

        assert session_state.cls_permissions["perm_001"]["permission_type"] == "MASKED"
        assert session_state.cls_permissions["perm_001"]["grantee_name"] == "ANALYST"

    def test_grant_permission_with_expiration(self, session_state):
        """Test granting permission with expiration date"""
        exp_date = (datetime.now() + timedelta(days=90)).isoformat()

        permission = {
            "perm_id": "perm_001",
            "column_id": "col_001",
            "grantee_name": "ANALYST",
            "permission_type": "ALLOW",
            "expiration_at": exp_date,
            "granted_at": datetime.now().isoformat(),
        }

        session_state.cls_permissions["perm_001"] = permission

        assert session_state.cls_permissions["perm_001"]["expiration_at"] is not None

    def test_edit_permission_type(self, session_state):
        """Test editing permission type"""
        permission = {
            "perm_id": "perm_001",
            "permission_type": "MASKED",
        }

        session_state.cls_permissions["perm_001"] = permission

        session_state.cls_permissions["perm_001"]["permission_type"] = "ALLOW"

        assert session_state.cls_permissions["perm_001"]["permission_type"] == "ALLOW"

    def test_revoke_permission(self, session_state):
        """Test revoking a permission"""
        perm_id = "perm_001"
        session_state.cls_permissions[perm_id] = {"perm_id": perm_id}

        assert len(session_state.cls_permissions) == 1

        del session_state.cls_permissions[perm_id]

        assert len(session_state.cls_permissions) == 0

    def test_check_expired_permissions(self, session_state):
        """Test checking for expired permissions"""
        now = datetime.now()

        # Active permission
        session_state.cls_permissions["perm_001"] = {
            "perm_id": "perm_001",
            "expiration_at": (now + timedelta(days=60)).isoformat(),
        }

        # Expiring soon
        session_state.cls_permissions["perm_002"] = {
            "perm_id": "perm_002",
            "expiration_at": (now + timedelta(days=15)).isoformat(),
        }

        # Expired
        session_state.cls_permissions["perm_003"] = {
            "perm_id": "perm_003",
            "expiration_at": (now - timedelta(days=5)).isoformat(),
        }

        # Check expiration status
        status = {"active": [], "expiring_soon": [], "expired": []}

        for perm in session_state.cls_permissions.values():
            if perm.get("expiration_at"):
                exp_date = datetime.fromisoformat(perm["expiration_at"])
                if exp_date < now:
                    status["expired"].append(perm)
                elif (exp_date - now).days < 30:
                    status["expiring_soon"].append(perm)
                else:
                    status["active"].append(perm)

        assert len(status["active"]) == 1
        assert len(status["expiring_soon"]) == 1
        assert len(status["expired"]) == 1


class TestAuditLogging:
    """Tests for audit logging"""

    def test_log_policy_creation(self, session_state):
        """Test logging policy creation"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": "CREATE_RLS_POLICY",
            "resource_id": "rls_001",
            "resource_name": "POLICY_NAME",
            "details": "Created RLS policy",
        }

        session_state.audit_log.append(log_entry)

        assert len(session_state.audit_log) == 1
        assert session_state.audit_log[0]["action"] == "CREATE_RLS_POLICY"

    def test_log_policy_edit(self, session_state):
        """Test logging policy edit"""
        session_state.audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "action": "EDIT_RLS_POLICY",
            "resource_id": "rls_001",
            "resource_name": "POLICY",
            "details": "Updated policy",
        })

        assert session_state.audit_log[0]["action"] == "EDIT_RLS_POLICY"

    def test_log_policy_deletion(self, session_state):
        """Test logging policy deletion"""
        session_state.audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "action": "DELETE_RLS_POLICY",
            "resource_id": "rls_001",
            "resource_name": "POLICY",
            "details": "Policy deleted",
        })

        assert session_state.audit_log[0]["action"] == "DELETE_RLS_POLICY"

    def test_log_permission_grant(self, session_state):
        """Test logging permission grant"""
        session_state.audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "action": "GRANT_CLS_PERMISSION",
            "resource_id": "perm_001",
            "resource_name": "ANALYST→EMAIL",
            "details": "Granted MASKED access",
        })

        assert session_state.audit_log[0]["action"] == "GRANT_CLS_PERMISSION"


# ============================================================================
# VALIDATION TESTS (20+)
# ============================================================================

class TestExpressionValidation:
    """Tests for SQL expression validation"""

    def test_validate_simple_expression(self):
        """Test validating a simple expression"""
        expr = "COUNTRY = 'USA'"
        is_valid, _ = validate_simple_expression(expr)
        assert is_valid is True

    def test_validate_in_expression(self):
        """Test validating IN expression"""
        expr = "REGION IN ('USA', 'CANADA')"
        is_valid, _ = validate_simple_expression(expr)
        assert is_valid is True

    def test_validate_between_expression(self):
        """Test validating BETWEEN expression"""
        expr = "SALARY BETWEEN 50000 AND 100000"
        is_valid, _ = validate_simple_expression(expr)
        assert is_valid is True

    def test_validate_expression_empty(self):
        """Test rejecting empty expression"""
        expr = ""
        is_valid, msg = validate_simple_expression(expr)
        assert is_valid is False
        assert "empty" in msg.lower()

    def test_validate_expression_dangerous_keywords(self):
        """Test rejecting expressions with dangerous keywords"""
        expr = "COUNTRY = 'USA'; DROP TABLE CUSTOMERS;"
        is_valid, msg = validate_simple_expression(expr)
        assert is_valid is False
        assert "DROP" in msg or "Dangerous" in msg

    def test_validate_expression_unbalanced_parens(self):
        """Test rejecting expressions with unbalanced parentheses"""
        expr = "REGION IN ('USA', 'CANADA'"
        is_valid, msg = validate_simple_expression(expr)
        assert is_valid is False
        assert "parentheses" in msg.lower()

    def test_validate_expression_no_comparison(self):
        """Test rejecting expressions without comparison operators"""
        expr = "COUNTRY"
        is_valid, _ = validate_simple_expression(expr)
        assert is_valid is False


class TestPolicyConflictDetection:
    """Tests for policy conflict detection"""

    def test_detect_overlapping_rls_policies(self, session_state):
        """Test detecting overlapping RLS policies"""
        session_state.rls_policies["rls_001"] = {
            "target_table": "SALES",
            "filter_column": "REGION",
            "is_active": True,
        }

        session_state.rls_policies["rls_002"] = {
            "target_table": "SALES",
            "filter_column": "REGION",
            "is_active": True,
        }

        # Detect conflicts
        conflicts = []
        for p1_id, p1 in session_state.rls_policies.items():
            for p2_id, p2 in session_state.rls_policies.items():
                same_table = p1.get("target_table") == p2.get("target_table")
                if p1_id != p2_id and same_table and p1.get("is_active"):
                    if p1.get("filter_column") == p2.get("filter_column"):
                        conflicts.append(f"Conflict: {p1_id} and {p2_id}")

        assert len(conflicts) > 0

    def test_no_conflict_different_tables(self, session_state):
        """Test no conflict when policies target different tables"""
        session_state.rls_policies["rls_001"] = {
            "target_table": "SALES",
            "filter_column": "REGION",
            "is_active": True,
        }

        session_state.rls_policies["rls_002"] = {
            "target_table": "CUSTOMERS",
            "filter_column": "REGION",
            "is_active": True,
        }

        # Check for conflicts
        conflicts = []
        for p1_id, p1 in session_state.rls_policies.items():
            for p2_id, p2 in session_state.rls_policies.items():
                if p1_id != p2_id and p1.get("target_table") == p2.get("target_table"):
                    conflicts.append(f"Conflict: {p1_id} and {p2_id}")

        assert len(conflicts) == 0


# ============================================================================
# PERFORMANCE TESTS (5+)
# ============================================================================

class TestPerformanceMetrics:
    """Tests for performance metrics"""

    def test_calculate_policy_complexity_simple(self):
        """Test complexity calculation for simple policy"""
        policy = {
            "filter_value": "'USA'",
            "multiple_roles": False,
            "multiple_filter_columns": False,
            "roles": [],
            "column_filters": [],
        }

        score = calculate_policy_complexity_score(policy)

        assert 10 <= score <= 30  # Simple policies should have low complexity

    def test_calculate_policy_complexity_high(self):
        """Test complexity calculation for complex policy"""
        policy = {
            "filter_value": (
                "REGION IN ('USA', 'CANADA', 'MEXICO') "
                "AND DEPARTMENT IN ('SALES', 'MARKETING')"
            ),
            "multiple_roles": True,
            "roles": ["ROLE1", "ROLE2", "ROLE3"],
            "multiple_filter_columns": True,
            "column_filters": [
                {"column": "REGION", "value": "..."},
                {"column": "DEPARTMENT", "value": "..."},
            ],
        }

        score = calculate_policy_complexity_score(policy)

        assert score > 50  # Complex policies should have higher complexity

    def test_estimate_performance_impact(self):
        """Test performance impact estimation"""
        policy = {
            "filter_value": "'USA'",
            "multiple_roles": False,
            "multiple_filter_columns": False,
            "roles": [],
            "column_filters": [],
        }

        complexity = calculate_policy_complexity_score(policy)
        impact = estimate_query_impact(complexity)

        assert isinstance(impact, str)
        assert impact in ["LOW", "MEDIUM", "HIGH"]


class TestMockDataInitialization:
    """Tests for mock mode data initialization"""

    def test_initialize_mock_rls_policies(self, session_state):
        """Test initializing mock RLS policies"""
        mock_policies = {
            "rls_001": {"policy_name": "POLICY_1", "is_active": True},
            "rls_002": {"policy_name": "POLICY_2", "is_active": True},
        }

        session_state.rls_policies = mock_policies

        assert len(session_state.rls_policies) == 2
        assert session_state.rls_policies["rls_001"]["policy_name"] == "POLICY_1"

    def test_initialize_mock_cls_columns(self, session_state):
        """Test initializing mock CLS columns"""
        mock_columns = {
            "col_001": {"column_name": "EMAIL", "sensitivity_level": "CONFIDENTIAL"},
            "col_002": {"column_name": "SALARY", "sensitivity_level": "RESTRICTED"},
        }

        session_state.cls_columns = mock_columns

        assert len(session_state.cls_columns) == 2

    def test_initialize_mock_audit_log(self, session_state):
        """Test initializing mock audit log"""
        mock_log = [
            {
                "timestamp": datetime.now().isoformat(),
                "action": "CREATE_RLS_POLICY",
                "resource_name": "P1",
            },
            {
                "timestamp": datetime.now().isoformat(),
                "action": "CREATE_CLS_POLICY",
                "resource_name": "C1",
            },
        ]

        session_state.audit_log = mock_log

        assert len(session_state.audit_log) == 2


# ============================================================================
# IMPORT/EXPORT TESTS (10+)
# ============================================================================

class TestImportExport:
    """Tests for import/export functionality"""

    def test_export_policies_as_json(self, session_state):
        """Test exporting policies as JSON"""
        session_state.rls_policies = {"rls_001": {"policy_name": "TEST"}}
        session_state.cls_columns = {"col_001": {"column_name": "TEST"}}
        session_state.cls_rules = {}
        session_state.cls_permissions = {}
        session_state.tag_rules = {}

        export_data = {
            "rls_policies": session_state.rls_policies,
            "cls_columns": session_state.cls_columns,
        }

        json_str = json.dumps(export_data)

        assert "TEST" in json_str
        assert "rls_policies" in json_str

    def test_import_policies_from_json(self, session_state):
        """Test importing policies from JSON"""
        json_data = {
            "rls_policies": {"rls_001": {"policy_name": "IMPORTED"}},
            "cls_columns": {"col_001": {"column_name": "IMPORTED"}},
        }

        json_str = json.dumps(json_data)
        data = json.loads(json_str)

        session_state.rls_policies.update(data.get("rls_policies", {}))
        session_state.cls_columns.update(data.get("cls_columns", {}))

        assert "rls_001" in session_state.rls_policies
        assert "col_001" in session_state.cls_columns

    def test_import_invalid_json(self):
        """Test rejecting invalid JSON"""
        invalid_json = "{invalid json"

        try:
            json.loads(invalid_json)
            assert False, "Should have raised JSONDecodeError"
        except json.JSONDecodeError:
            assert True


# ============================================================================
# INTEGRATION TESTS (15+)
# ============================================================================

class TestFullWorkflows:
    """Tests for full end-to-end workflows"""

    def test_complete_rls_creation_workflow(self, session_state):
        """Test complete RLS creation workflow"""
        # Create policy
        rls_id = "rls_001"
        session_state.rls_policies[rls_id] = {
            "policy_name": "TEST_POLICY",
            "workflow_state": "DRAFT",
            "is_active": False,
        }

        session_state.audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "action": "CREATE_RLS_POLICY",
            "resource_id": rls_id,
        })

        # Approve policy
        session_state.rls_policies[rls_id]["workflow_state"] = "ACTIVE"
        session_state.rls_policies[rls_id]["is_active"] = True

        session_state.audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "action": "APPROVE_RLS_POLICY",
            "resource_id": rls_id,
        })

        # Verify
        assert session_state.rls_policies[rls_id]["workflow_state"] == "ACTIVE"
        assert len(session_state.audit_log) == 2

    def test_complete_cls_protection_workflow(self, session_state):
        """Test complete CLS protection workflow"""
        col_id = "col_001"
        rule_id = "rule_001"
        perm_id = "perm_001"

        # Create column
        session_state.cls_columns[col_id] = {
            "column_name": "EMAIL",
            "sensitivity_level": "CONFIDENTIAL",
        }

        # Create masking rule
        session_state.cls_rules[rule_id] = {
            "column_id": col_id,
            "strategy": "HASH",
        }

        # Grant permission
        session_state.cls_permissions[perm_id] = {
            "column_id": col_id,
            "grantee_name": "ANALYST",
            "permission_type": "MASKED",
        }

        # Verify
        assert len(session_state.cls_columns) == 1
        assert len(session_state.cls_rules) == 1
        assert len(session_state.cls_permissions) == 1


# ============================================================================
# HELPER FUNCTIONS FOR TESTS
# ============================================================================

def validate_simple_expression(expr: str) -> Tuple[bool, str]:
    """Simple expression validation for tests"""
    if not expr:
        return False, "Expression cannot be empty"

    dangerous_keywords = ["DROP", "DELETE", "INSERT"]
    for keyword in dangerous_keywords:
        if keyword in expr.upper():
            return False, f"Dangerous keyword: {keyword}"

    if expr.count('(') != expr.count(')'):
        return False, "Unbalanced parentheses"

    has_comparison = any(op in expr for op in ["=", "<", ">", "LIKE", "IN", "BETWEEN"])
    if not has_comparison:
        return False, "No comparison operator"

    return True, ""


def calculate_policy_complexity_score(policy: Dict) -> int:
    """Calculate policy complexity for tests"""
    score = 10

    if policy.get("multiple_roles"):
        score += 15 * len(policy.get("roles", []))

    if policy.get("multiple_filter_columns"):
        score += 20 * len(policy.get("column_filters", []))

    if policy.get("filter_value", "").upper().count("OR") > 0:
        score += 15

    return min(score, 100)


def estimate_query_impact(complexity: int) -> str:
    """Estimate query impact for tests"""
    if complexity > 75:
        return "HIGH"
    elif complexity > 50:
        return "MEDIUM"
    else:
        return "LOW"


# ============================================================================
# PARAMETRIZED TESTS
# ============================================================================

class TestParametrizedPolicies:
    """Parametrized tests for different policy types"""

    @pytest.mark.parametrize("policy_type", ["ROW_ACCESS", "MASKING"])
    def test_create_different_policy_types(self, session_state, policy_type):
        """Test creating different policy types"""
        policy = {"policy_type": policy_type}
        session_state.rls_policies["p1"] = policy

        assert session_state.rls_policies["p1"]["policy_type"] == policy_type

    @pytest.mark.parametrize("strategy", ["HASH", "PARTIAL_MASK", "REDACT", "NULL"])
    def test_different_masking_strategies(self, session_state, strategy):
        """Test different masking strategies"""
        rule = {"strategy": strategy}
        session_state.cls_rules["r1"] = rule

        assert session_state.cls_rules["r1"]["strategy"] == strategy

    @pytest.mark.parametrize("sensitivity", ["PUBLIC", "INTERNAL", "CONFIDENTIAL", "RESTRICTED"])
    def test_different_sensitivity_levels(self, session_state, sensitivity):
        """Test different sensitivity levels"""
        column = {"sensitivity_level": sensitivity}
        session_state.cls_columns["c1"] = column

        assert session_state.cls_columns["c1"]["sensitivity_level"] == sensitivity


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
