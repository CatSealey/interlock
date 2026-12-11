"""Tag-based DDM and policy review endpoints."""

from typing import Any, Dict, List, Optional
from datetime import datetime
from fastapi.responses import Response
from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field

from src.api.dependencies import get_cls_service, get_rls_service, get_security_governance_service
from src.api.v1.result_http import unwrap
from src.domain.security_governance.services import SecurityGovernanceService
from src.domain.security_governance.deployment import SecurityDeploymentService
from src.domain.security_governance.sql_preview import POLICY_TYPES, PolicySQLPreviewService
from src.domain.security_governance.engine import SnowflakeSecurityEngineAdapter
from src.domain.column_level_security.services import CLSService
from src.domain.rls.services import RLSService
from src.domain.security_governance.advanced import (
    AdvancedMaskingExpressionBuilder,
    ApprovalChainService,
    AttestationService,
    BreakGlassService,
    CatalogMetadataParser,
    ComplianceReportService,
    ConditionalMaskingBuilder,
    LineageImpactAnalyzer,
    LookupHealthAnalyzer,
    LookupViewWrapper,
    PerformanceEstimator,
    ProductionExecutionGuard,
    QueryImpactAnalyzer,
    GovernanceScheduler,
    SQLAstParser,
    SecurityGapScanner,
    TagLineageService,
    SQLDiffService,
    SQLPolicyValidator,
    TagConflictResolver,
    TagDiscoveryService,
    TagPriorityService,
)
from src.domain.core.exceptions import ConfigurationError, ValidationError

router = APIRouter(prefix="/api/v1", tags=["security-governance"])
break_glass_service = BreakGlassService()


class TagBindingRequest(BaseModel):
    """Request model for binding a tag to an asset."""
    tag_key: str
    tag_value: str
    policy_id: str
    asset_name: str
    created_by: str = ""


class TagBindingResponse(TagBindingRequest):
    """Response model for a tag binding."""
    model_config = ConfigDict(from_attributes=True)
    binding_id: str
    created_at: str


class ReviewRequest(BaseModel):
    """Request model for submitting a policy review."""
    policy_id: str
    policy_type: str
    submitted_by: str
    sql_text: str = ""


class ReviewDecision(BaseModel):
    """Request model for deciding a policy review."""
    approved: bool
    actor: str
    comment: str = ""


class PolicyReviewResponse(ReviewRequest):
    """Response model for a policy review."""
    model_config = ConfigDict(from_attributes=True)
    review_id: str
    state: str
    sql_text: str = ""
    reviewer: Optional[str] = None
    comment: Optional[str] = None
    created_at: str
    updated_at: str


class CoverageSection(BaseModel):
    """Model for coverage section in the dashboard response."""
    total_columns: int
    protected_columns: int
    coverage_percentage: float


class DashboardResponse(BaseModel):
    """Response model for the dashboard."""
    overall_score: float
    rls: Dict[str, Any]
    cls: CoverageSection
    tag_bindings: int
    pending_reviews: int
    masking_rules_count: int
    gaps: List[str]


class SQLValidationRequest(BaseModel):
    """Request model for SQL validation."""
    sql: str
    policy_type: str


class SQLDiffRequest(BaseModel):
    """Request model for SQL diff."""
    before: str
    after: str


class DiscoveryRequest(BaseModel):
    """Request model for tag discovery."""
    column_names: List[str] = []
    samples: Dict[str, List[str]] = {}


class TagPriorityRequest(BaseModel):
    """Request model for tag priority ranking."""
    tag_values: List[str]


class LookupHealthRequest(BaseModel):
    """Request model for lookup health analysis."""
    users: List[str]
    entitlements: List[Dict[str, str]]


class MaskingExpressionRequest(BaseModel):
    """Request model for generating a masking expression."""
    value_expression: str = "payload"
    path: str = "ssn"


class ConflictRequest(BaseModel):
    """Request model for resolving tag conflicts."""
    tag_values: List[str]
    override: Optional[str] = None


class CatalogRequest(BaseModel):
    """Request model for cataloging assets."""
    rows: List[Dict[str, Any]]


class LineageRequest(BaseModel):
    """Request model for lineage impact analysis."""
    sql: str
    column: str = "SSN"


class ConditionalMaskRequest(BaseModel):
    """Request model for generating a conditional masking expression."""
    value_expression: str
    condition: str
    masked_value: str
    data_type: str


class ProductionGuardRequest(BaseModel):
    """Request model for production execution guard."""
    environment: str
    approved: bool = False
    break_glass_ticket: Optional[str] = None


class BreakGlassRequestModel(BaseModel):
    """Request model for creating a break glass session."""
    policy_id: str
    ticket_reference: str
    requested_by: str
    expires_at: str


class AttestationRequest(BaseModel):
    """Request model for attestation due items."""
    policies: List[Dict[str, Any]]
    now: Optional[str] = None
    notice_days: int = 14


class ASTRequest(BaseModel):
    """Request model for parsing SQL AST."""
    sql: str
    before: Optional[str] = None
    engine: str = "SNOWFLAKE"


class ApprovalRequest(BaseModel):
    """Request model for approval chain evaluation."""
    submitter: str
    approvers: List[str]
    sensitivity: str


class GapScanRequest(BaseModel):
    """Request model for scanning security gaps."""
    rls_tables: List[str]
    cls_columns: List[Dict[str, Any]]
    bindings: List[Dict[str, Any]] = []
    policy_reviews: List[Dict[str, Any]] = []


class PerformanceRequest(BaseModel):
    """Request model for performance estimation."""
    baseline_ms: float
    secured_ms: float
    baseline_credits: float = 0.0
    secured_credits: float = 0.0


class DeploymentRequest(BaseModel):
    """Request model for generating a deployment plan."""
    model_config = ConfigDict(populate_by_name=True)
    policy_id: str
    name: str
    database: str
    schema_name: str = Field(alias="schema")
    table: str
    expression: str
    determinant_columns: List[str]
    environment: str = "DEVELOPMENT"
    approved: bool = False


class TagRemovalRequest(BaseModel):
    """Request model for removing a tag binding."""
    asset_name: str
    confirmed: bool
    second_confirmation: bool


class CompliancePackRequest(BaseModel):
    """Request model for generating a compliance pack."""
    policies: List[Dict[str, Any]]
    reviews: List[Dict[str, Any]]
    frameworks: Optional[List[str]] = None


@router.get("/ddm/taxonomy")
async def get_taxonomy(
    service: SecurityGovernanceService = Depends(
        get_security_governance_service)) -> Dict[str, List[str]]:
    """Return get taxonomy."""
    return service.taxonomy()


@router.get("/ddm/bindings", response_model=List[TagBindingResponse])
async def list_bindings(
    service: SecurityGovernanceService = Depends(
        get_security_governance_service)) -> List[Dict[str, Any]]:
    """Return list bindings."""
    return [binding.to_dict() for binding in unwrap(service.list_bindings())]


@router.post("/ddm/bindings")
async def bind_tag(
    request: TagBindingRequest,
    service: SecurityGovernanceService = Depends(get_security_governance_service)
) -> Dict[str, Any]:
    """Execute the bind tag operation."""
    return unwrap(service.bind_tag(**request.model_dump())).to_dict()


@router.get("/reviews", response_model=List[PolicyReviewResponse])
async def list_reviews(
    pending_only: bool = False,
    service: SecurityGovernanceService = Depends(get_security_governance_service)
) -> List[Dict[str, Any]]:
    """Return list reviews."""
    return [review.to_dict() for review in unwrap(service.list_reviews(pending_only))]


@router.post("/reviews", response_model=PolicyReviewResponse)
async def submit_review(
    request: ReviewRequest,
    service: SecurityGovernanceService = Depends(get_security_governance_service)
) -> Dict[str, Any]:
    """Execute the submit review operation."""
    return unwrap(service.submit_review(**request.model_dump())).to_dict()


@router.post("/reviews/{review_id}/decision")
async def decide_review(
    review_id: str,
    request: ReviewDecision,
    service: SecurityGovernanceService = Depends(get_security_governance_service)
) -> Dict[str, Any]:
    """Execute the decide review operation."""
    return unwrap(service.decide_review(review_id, **request.model_dump())).to_dict()


@router.post("/reviews/validate-sql")
async def validate_sql(request: SQLValidationRequest) -> Dict[str, Any]:
    """Execute the validate sql operation."""
    result = SQLPolicyValidator().validate(request.sql, request.policy_type)
    return {"valid": result.valid, "errors": list(result.errors)}


@router.post("/reviews/diff")
async def review_diff(request: SQLDiffRequest) -> Dict[str, List[str]]:
    """Execute the review diff operation."""
    return {"diff": SQLDiffService().unified_diff(request.before, request.after)}


@router.post("/ddm/discover")
async def discover_tags(request: DiscoveryRequest) -> Dict[str, Any]:
    """Return discover tags."""
    service = TagDiscoveryService()
    return {
        "column_matches": [item.__dict__ for item in service.discover_columns(
            request.column_names)],
        "sample_matches": {column: [item.__dict__ for item in service.profile_samples(
            column, values)] for column, values in request.samples.items()}}


@router.post("/ddm/priority")
async def rank_tags(request: TagPriorityRequest) -> Dict[str, List[Dict[str, Any]]]:
    """Execute the rank tags operation."""
    return {"ranked": [{
        "tag": tag,
        "priority": priority
        } for tag, priority in TagPriorityService().rank(request.tag_values)]}


@router.post("/ddm/conflicts")
async def resolve_tag_conflict(request: ConflictRequest) -> Dict[str, Any]:
    """Execute the resolve tag conflict operation."""
    return TagConflictResolver().resolve(request.tag_values, request.override)


@router.get("/rls/policies/{policy_name}/preview")
async def preview_rls_policy(
    policy_name: str,
    limit: int = 50,
    rls_service: RLSService = Depends(get_rls_service),
) -> Dict[str, Any]:
    """Sample real rows from the policy's table and show which stay visible under it."""
    return unwrap(rls_service.preview_policy(policy_name, limit))


@router.post("/rls/lookup-health")
async def lookup_health(request: LookupHealthRequest) -> Dict[str, Any]:
    """Execute the lookup health operation."""
    return LookupHealthAnalyzer().analyze(request.users, request.entitlements)


@router.post("/rls/query-impact")
async def query_impact(request: SQLValidationRequest) -> Dict[str, Any]:
    """Execute the query impact operation."""
    return QueryImpactAnalyzer().analyze(request.sql)


@router.post("/cls/masking-expression/json-path")
async def json_path_mask(request: MaskingExpressionRequest) -> Dict[str, str]:
    """Execute the json path mask operation."""
    return {"expression": AdvancedMaskingExpressionBuilder.json_path_mask(
        request.value_expression, request.path)}


@router.post("/catalog/column-masks")
async def parse_column_masks(request: CatalogRequest) -> Dict[str, Any]:
    """Return parse column masks."""
    return {"columns": CatalogMetadataParser().parse_column_masks(request.rows)}


@router.post("/catalog/audit-events")
async def parse_audit_events(request: CatalogRequest) -> Dict[str, Any]:
    """Return parse audit events."""
    return {"events": CatalogMetadataParser().parse_audit_events(request.rows)}


@router.post("/cls/lineage-impact")
async def lineage_impact(request: LineageRequest) -> Dict[str, Any]:
    """Execute the lineage impact operation."""
    analyzer = LineageImpactAnalyzer()
    return {
        "dependencies": analyzer.dependencies(request.sql),
        "breaking_changes": analyzer.breaking_changes(request.sql, request.column)}


@router.post("/cls/conditional-mask")
async def conditional_mask(request: ConditionalMaskRequest) -> Dict[str, str]:
    """Execute the conditional mask operation."""
    return {"expression": ConditionalMaskingBuilder().build(**request.model_dump())}


@router.post("/execution/guard")
async def execution_guard(request: ProductionGuardRequest) -> Dict[str, bool]:
    """Execute the execution guard operation."""
    ProductionExecutionGuard().assert_allowed(**request.model_dump())
    return {"allowed": True}


@router.post("/break-glass")
async def create_break_glass(request: BreakGlassRequestModel) -> Dict[str, Any]:
    """Create or render create break glass."""
    return break_glass_service.create(**request.model_dump()).__dict__


@router.post("/dashboard/attestation")
async def attestation_due(request: AttestationRequest) -> Dict[str, Any]:
    """Execute the attestation due operation."""
    now = datetime.fromisoformat(request.now) if request.now else None
    return {"due": AttestationService().due_items(request.policies, now, request.notice_days)}


@router.post("/dashboard/compliance-export")
async def compliance_export(request: CatalogRequest) -> Response:
    """Execute the compliance export operation."""
    policies = request.rows
    report = ComplianceReportService().csv_report(policies, [])
    return Response(
        content=report,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=security-compliance.csv"})


@router.post("/dashboard/compliance-pack")
async def compliance_pack(request: CompliancePackRequest) -> Dict[str, Any]:
    """Execute the compliance pack operation."""
    return ComplianceReportService().compliance_pack(
        request.policies, request.reviews, request.frameworks)


@router.post("/reviews/ast")
async def parse_ast(request: ASTRequest) -> Dict[str, Any]:
    """Return parse ast."""
    parser = SQLAstParser()
    current = parser.parse(request.sql).__dict__
    return {
        "ast": current,
        "engine_validation": parser.validate_engine(request.sql, request.engine),
        "structural_diff": parser.structural_diff(
            request.before, request.sql) if request.before else None}


@router.post("/reviews/approval-chain")
async def approval_chain(request: ApprovalRequest) -> Dict[str, Any]:
    """Execute the approval chain operation."""
    return ApprovalChainService().approve(**request.model_dump())


@router.post("/dashboard/gaps")
async def scan_gaps(request: GapScanRequest) -> Dict[str, Any]:
    """Execute the scan gaps operation."""
    return {"gaps": SecurityGapScanner().scan(**request.model_dump())}


@router.post("/dashboard/performance")
async def estimate_performance(request: PerformanceRequest) -> Dict[str, float]:
    """Execute the estimate performance operation."""
    return PerformanceEstimator().estimate(**request.model_dump())


@router.post("/ddm/lineage/propagate")
async def propagate_lineage(
    source_asset: str, derived_assets: List[str], bindings: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Execute the propagate lineage operation."""
    return {"bindings": TagLineageService().propagate(source_asset, derived_assets, bindings)}


@router.post("/ddm/lineage/remove")
async def remove_lineage_tag(
    request: TagRemovalRequest,
    service: SecurityGovernanceService = Depends(
        get_security_governance_service)) -> Dict[str, bool]:
    """Apply the remove lineage tag operation."""
    unwrap(service.remove_binding(
        request.asset_name, request.confirmed, request.second_confirmation))
    return {"removed": True}


@router.post("/rls/lookup-view")
async def lookup_view(
    view_name: str, source_table: str, materialized: bool = False) -> Dict[str, str]:
    """Execute the lookup view operation."""
    wrapper = LookupViewWrapper()
    statement = wrapper.create_materialized_view(
        view_name, source_table) if materialized else wrapper.create_secure_view(
            view_name, source_table)
    return {"statement": statement}


@router.post("/scheduler/run")
async def run_scheduler(
    policies: List[Dict[str, Any]], reviews: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Execute the run scheduler operation."""
    return GovernanceScheduler().run(policies, reviews)


@router.post("/deployment/plan")
async def deployment_plan(request: DeploymentRequest) -> Dict[str, Any]:
    """Execute the deployment plan operation."""
    payload = request.model_dump()
    payload["schema"] = payload.pop("schema_name")
    plan = SecurityDeploymentService(
        SnowflakeSecurityEngineAdapter(), _UnavailableExecutor()).plan_row_policy(**payload)
    return plan.__dict__


@router.get("/policy-review/sql-preview/{policy_type}")
async def sql_preview(
    policy_type: str,
    rls_service: RLSService = Depends(get_rls_service),
    cls_service: CLSService = Depends(get_cls_service),
    governance_service: SecurityGovernanceService = Depends(get_security_governance_service),
) -> Dict[str, Any]:
    """Read-only deployment SQL for the stored policies of one type (RLS, MASKING, TAG).

    Never executes DDL. ``available`` is false, with a reason, when this
    provider cannot generate SQL for the type; individual policies that cannot
    be rendered carry their own ``error``.
    """
    if policy_type.upper() not in POLICY_TYPES:
        raise ValidationError(
            f"Unknown policy type '{policy_type}'; expected one of {', '.join(POLICY_TYPES)}")
    return PolicySQLPreviewService(rls_service, cls_service, governance_service).preview(
        policy_type).to_dict()


class _UnavailableExecutor:
    def execute(self, sql: str, params: Optional[Any] = None, use_cache: bool = False) -> Any:
        """Refuse execution: this endpoint plans statements, it never runs them.

        Typed so that a caller which does try to execute gets the standard
        error envelope rather than an unhandled RuntimeError.
        """
        raise ConfigurationError(
            "This endpoint builds a plan only; no database executor is attached."
        )


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    rls_service: RLSService = Depends(get_rls_service),
    cls_service: CLSService = Depends(get_cls_service),
    governance_service: SecurityGovernanceService = Depends(get_security_governance_service),
) -> Dict[str, Any]:
    """Return get dashboard."""
    rls_stats = unwrap(rls_service.get_coverage_stats()).__dict__
    cls_policies = list(cls_service.policies.values())
    total_columns = sum(len(policy.columns) for policy in cls_policies)
    protected_columns = sum(
        1 for policy in cls_policies for column in policy.columns
        if column.sensitivity_level and any(
            rule.column_id == column.column_name for rule in policy.masking_rules)
    )
    bindings = unwrap(governance_service.list_bindings())
    pending_reviews = unwrap(governance_service.list_reviews(pending_only=True))
    gaps = list(rls_stats["unprotected_tables"])
    gaps.extend(
        f"{policy.table_name}.{column.column_name}"
        for policy in cls_policies for column in policy.columns
        if column.contains_pii and not any(
            rule.column_id == column.column_name for rule in policy.masking_rules)
    )
    rls_score = rls_stats["coverage_percentage"]
    cls_score = (protected_columns / total_columns * 100) if total_columns else 100.0
    return {
        "overall_score": round((rls_score + cls_score) / 2, 2),
        "rls": rls_stats,
        "cls": {
            "total_columns": total_columns,
            "protected_columns": protected_columns,
            "coverage_percentage": round(cls_score, 2)
        },
        "tag_bindings": len(bindings),
        "pending_reviews": len(pending_reviews),
        "masking_rules_count": sum(len(policy.masking_rules) for policy in cls_policies),
        "gaps": gaps,
    }
