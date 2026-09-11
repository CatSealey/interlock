"""Unit tests for the security engine adapters."""

import pytest

from src.domain.core.exceptions import GovernanceViolationError

from src.domain.security_governance.engine import (
    DatabricksSecurityEngineAdapter,
    PostgreSQLSecurityEngineAdapter,
    SnowflakeSecurityEngineAdapter,
)
from src.domain.security_governance.advanced import (
    SQLDiffService,
    SQLPolicyValidator,
    TagDiscoveryService,
    TagPriorityService,
)
from src.domain.security_governance.advanced import (
    AdvancedMaskingExpressionBuilder,
    ApprovalChainService,
    AttestationService,
    BreakGlassService,
    CatalogMetadataParser,
    ComplianceReportService,
    ConditionalMaskingBuilder,
    GovernanceScheduler,
    LineageImpactAnalyzer,
    LookupHealthAnalyzer,
    LookupViewWrapper,
    PerformanceEstimator,
    ProductionExecutionGuard,
    QueryImpactAnalyzer,
    RLSDryRunService,
    SQLAstParser,
    SecurityGapScanner,
    TagConflictResolver,
    TagLineageService,
)
from src.domain.security_governance.expressions import (
    MaskingExpressionBuilder,
    RLSExpressionBuilder,
)
from src.domain.security_governance.deployment import SecurityDeploymentService


def test_snowflake_security_ddl_generation() -> None:
    """Test that the Snowflake security engine adapter generates correct DDL statements."""
    adapter = SnowflakeSecurityEngineAdapter()
    assert "CREATE OR REPLACE ROW ACCESS POLICY" in adapter.create_row_access_policy(
        "RLS_POLICY", "STRING", "TRUE")
    assert "MODIFY COLUMN SSN SET MASKING POLICY" in adapter.attach_masking_policy(
        "DB", "PUBLIC", "USERS", "SSN", "MASK_SSN")
    assert "CREATE TAG IF NOT EXISTS GOV_PII" in adapter.create_tag("GOV_PII", "SSN")


def test_snowflake_security_ddl_rejects_injected_identifiers() -> None:
    """Test that the Snowflake security engine adapter rejects identifiers with SQL injection."""
    with pytest.raises(ValueError):
        SnowflakeSecurityEngineAdapter().create_tag("GOV_PII; DROP TABLE USERS", "SSN")


def test_databricks_security_ddl_generation() -> None:
    """Test that the Databricks security engine adapter generates correct DDL statements."""
    adapter = DatabricksSecurityEngineAdapter()
    assert "CREATE ROW FILTER" in adapter.create_row_access_policy(
        "FILTER_REGION", "STRING", "region = current_user()")
    assert "SET ROW FILTER" in adapter.attach_row_access_policy(
        "CATALOG", "SCHEMA", "ORDERS", "FILTER_REGION", ["REGION"])
    assert "CREATE COLUMN MASK" in adapter.create_masking_policy(
        "MASK_EMAIL", "STRING", "STRING", "'MASKED'")


def test_postgresql_security_ddl_generation() -> None:
    """Test that the PostgreSQL security engine adapter generates correct DDL statements."""
    adapter = PostgreSQLSecurityEngineAdapter()
    assert "CREATE POLICY" in adapter.create_row_access_policy(
        "orders_policy", "orders", "tenant_id = current_user")
    assert "ENABLE ROW LEVEL SECURITY" in adapter.attach_row_access_policy(
        "db", "public", "orders", "orders_policy")
    assert "CREATE VIEW" in adapter.create_masking_policy(
        "masked_orders", "TEXT", "TEXT", "email")


def test_advanced_governance_algorithms() -> None:
    """Test that advanced governance algorithms work as expected."""
    assert SQLPolicyValidator().validate("VAL IS NOT NULL", "CLS").valid
    assert not SQLPolicyValidator().validate("SELECT 1", "RLS").valid
    assert any(line.startswith("+") for line in SQLDiffService().unified_diff("old", "new"))
    assert TagDiscoveryService().discover_columns(["customer_email"])[0].tag_value == "EMAIL"
    assert TagDiscoveryService().profile_samples("email", ["a@example.com"])[0].confidence == 1.0
    assert TagPriorityService().rank(["EMAIL", "SSN"])[0] == ("SSN", 100)


def test_security_guardrails() -> None:
    """Test that security guardrails and analyzers work as expected."""
    rows, diff = RLSDryRunService().evaluate([
        {"REGION": "US"}, {"REGION": "EU"}], "REGION = 'US'", {})
    assert len(rows) == 1 and diff.filtered_rows == 1
    assert RLSDryRunService().is_expression_supported("REGION = 'US' AND STATUS = 'ACTIVE'")
    assert not RLSDryRunService().is_expression_supported("REGION IN ('US', 'EU')")
    assert QueryImpactAnalyzer().analyze("EXISTS (SELECT 1)")["warnings"]
    assert LookupHealthAnalyzer().analyze(["u1"], [
        {"user_id": "u2", "parent_user_id": "u2"}])["healthy"] is False
    assert "OBJECT_INSERT" in AdvancedMaskingExpressionBuilder.json_path_mask("payload", "ssn")
    assert TagConflictResolver().resolve(["EMAIL", "SSN"])["selected"] == "SSN"


def test_advanced_lifecycle_and_lineage_guardrails() -> None:
    """Test that advanced lifecycle and lineage guardrails work as expected."""
    assert CatalogMetadataParser().parse_column_masks(
        [{"TABLE_NAME": "USERS", "COLUMN_NAME": "SSN", "POLICY_NAME": "MASK"}]
        )[0]["column"] == "SSN"
    analyzer = LineageImpactAnalyzer()
    assert analyzer.dependencies(
        "SELECT SSN FROM DB.USERS JOIN DB.ROLES ON USERS.SSN = ROLES.SSN"
        ) == ["DB.ROLES", "DB.USERS"]
    assert analyzer.breaking_changes("SELECT SSN FROM USERS GROUP BY SSN", "SSN")
    assert "IFF" in ConditionalMaskingBuilder().build(
        "VAL", "CONSENT = FALSE", "'MASKED'", "VARCHAR")
    with pytest.raises(GovernanceViolationError):
        ProductionExecutionGuard().assert_allowed("PRODUCTION", False)
    assert BreakGlassService().create("p1", "INC-1", "admin", "2099-01-01").active
    assert AttestationService().due_items(
        [{"policy_id": "p1", "expires_at": "2026-08-20T00:00:00"}]
        , now=__import__("datetime").datetime.fromisoformat("2026-08-19T00:00:00"))
    assert "record_type" in ComplianceReportService().csv_report([], [])
    assert "HIPAA" in ComplianceReportService().compliance_pack([], []) ["frameworks"]


def test_ast_approval_gap_performance_and_tag_lineage() -> None:
    """Test that AST parsing, approval chains, security gaps,
    performance estimation, and tag lineage work as expected."""
    parser = SQLAstParser()
    assert parser.parse("SELECT SSN FROM USERS").tables == ("USERS",)
    assert parser.structural_diff(
        "SELECT SSN FROM USERS", "SELECT SSN FROM USERS JOIN ROLES " \
        "ON USERS.ID = ROLES.ID")["added_tables"] == ["ROLES"]
    assert ApprovalChainService().approve(
        "creator", ["creator", "reviewer"], "RESTRICTED")["approved"] is False
    assert SecurityGapScanner().scan(["ORDERS"], [
        {"table_name": "USERS", "column_name": "SSN",
        "contains_pii": True, "masked": False}], [], [])
    assert PerformanceEstimator().estimate(10, 15)["latency_percentage"] == 50.0
    assert TagLineageService().propagate(
        "BASE", ["VIEW"], [{"asset_name": "BASE", "tag_value": "SSN"}])[0]["asset_name"] == "VIEW"
    assert "SECURE VIEW" in LookupViewWrapper().create_secure_view("V", "T")
    with pytest.raises(GovernanceViolationError):
        TagLineageService().remove("VIEW", True)
    assert SQLAstParser().validate_engine("SELECT 1", "SNOWFLAKE")["valid"]
    assert GovernanceScheduler().run([], []) ["draft_gaps"] == []


def test_structured_security_expression_generation() -> None:
    """Test that structured security expressions are generated correctly."""
    assert RLSExpressionBuilder.equals("REGION", "US") == "REGION = 'US'"
    assert RLSExpressionBuilder.in_set("REGION", ["US", "CA"]) == "REGION IN ('US', 'CA')"
    assert "EXISTS" in RLSExpressionBuilder.exists_in_entitlements(
        "CURRENT_USER()", "ENTITLEMENTS", "USER_ID")
    assert "SHA2" in MaskingExpressionBuilder.hashing_sha256()
    assert "RIGHT" in MaskingExpressionBuilder.partial_redaction()


def test_security_deployment_plan_and_production_guard() -> None:
    """Test that security deployment plans are generated and executed correctly."""
    class Executor:
        """Mock executor to capture executed statements."""
        def __init__(self) -> None:
            self.statements = []

        def execute(self, sql: str, params=None, use_cache=False):
            """Capture the SQL statement instead of executing it."""
            del params, use_cache
            self.statements.append(sql)
            return {"ok": True}

    executor = Executor()
    service = SecurityDeploymentService(SnowflakeSecurityEngineAdapter(), executor)
    plan = service.plan_row_policy(
        "p1", "RLS", "DB", "PUBLIC", "USERS", "TRUE", ["REGION"], "DEVELOPMENT")
    assert len(plan.statements) == 2
    assert service.execute(plan).success
    blocked = service.plan_row_policy(
        "p1", "RLS", "DB", "PUBLIC", "USERS", "TRUE", ["REGION"], "PRODUCTION")
    assert service.execute(blocked).success is False
