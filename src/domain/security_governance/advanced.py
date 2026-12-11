"""Pure advanced governance algorithms with no database or framework coupling."""

from dataclasses import dataclass
from difflib import unified_diff
import re
from typing import Any, Iterable, Optional, Sequence
from datetime import datetime, timedelta, timezone
import csv
import io
from src.domain.core.contracts import AuditLogger
from src.domain.core.exceptions import GovernanceViolationError


@dataclass(frozen=True)
class SQLValidationResult:
    """Result of validating a SQL expression for a policy."""
    valid: bool
    errors: tuple[str, ...] = ()


class SQLPolicyValidator:
    """Conservative validation for policy SQL before review submission."""

    _balanced = re.compile(r"^[^;]*(?:;)?$")

    def validate(self, sql: str, policy_type: str) -> SQLValidationResult:
        """Validate a policy expression using conservative structural rules."""
        errors: list[str] = []
        if not sql.strip():
            errors.append("SQL expression is required")
        if not self._balanced.fullmatch(sql.strip()):
            errors.append("SQL contains an unsupported statement separator")
        if sql.count("(") != sql.count(")"):
            errors.append("SQL parentheses are unbalanced")
        upper = sql.upper()
        if policy_type == "RLS" and "SELECT" in upper and "EXISTS" not in upper:
            errors.append("RLS subqueries must use EXISTS")
        if policy_type == "CLS" and "VAL" not in upper:
            errors.append("CLS expressions must reference VAL")
        return SQLValidationResult(not errors, tuple(errors))


class SQLDiffService:
    """Generate unified diffs for SQL expressions."""
    def unified_diff(self, before: str, after: str) -> list[str]:
        """Execute the unified diff operation."""
        return list(unified_diff(
            before.splitlines(), after.splitlines(),
            fromfile="before", tofile="after", lineterm=""))


@dataclass(frozen=True)
class TagDiscovery:
    """Result of discovering a tag for a column."""
    column_name: str
    tag_key: str
    tag_value: str
    confidence: float
    matches: tuple[str, ...]


class TagDiscoveryService:
    """Discover tags for columns based on names and sample values."""
    _patterns = {
        "SSN": re.compile(r"(?:^|[_-])ssn(?:$|[_-])", re.I),
        "TAX_ID": re.compile(r"(?:^|[_-])tax[_-]?id(?:$|[_-])", re.I),
        "EMAIL": re.compile(r"(?:^|[_-])e?mail(?:$|[_-])", re.I),
        "CREDIT_CARD": re.compile(r"(?:^|[_-])credit[_-]?card(?:$|[_-])", re.I),
        "PHONE": re.compile(r"(?:^|[_-])phone|mobile|telephone", re.I),
    }

    def discover_columns(self, column_names: Iterable[str]) -> list[TagDiscovery]:
        """Return discover columns."""
        discoveries: list[TagDiscovery] = []
        for column in column_names:
            for value, pattern in self._patterns.items():
                if pattern.search(column):
                    discoveries.append(
                        TagDiscovery(column, "GOV.PII_TYPE", value, 0.95, ("column_name",)))
        return discoveries

    def profile_samples(self, column_name: str, samples: Iterable[str]) -> list[TagDiscovery]:
        """Execute the profile samples operation."""
        values = list(samples)
        if not values:
            return []
        patterns = {
            "EMAIL": re.compile(
                r"^[^@\s]+@[^@\s]+\.[^@\s]+$"), "SSN": re.compile(r"^\d{3}-\d{2}-\d{4}$")}
        discoveries = []
        for tag_value, pattern in patterns.items():
            matches = sum(bool(pattern.fullmatch(value)) for value in values)
            if matches:
                discoveries.append(
                    TagDiscovery(
                        column_name, "GOV.PII_TYPE",
                        tag_value, matches / len(values), ("sample_value",)))
        return discoveries


class TagPriorityService:
    """Rank tags based on predefined priority weights."""
    _weights = {"SSN": 100, "CREDIT_CARD": 95, "TAX_ID": 90, "EMAIL": 70, "PHONE": 65}

    def rank(self, tag_values: Sequence[str]) -> list[tuple[str, int]]:
        """Execute the rank operation."""
        return sorted(((tag, self._weights.get(
            tag, 10)) for tag in set(tag_values)), key=lambda item: (-item[1], item[0]))


@dataclass(frozen=True)
class RowDiff:
    """Result of evaluating a structured RLS expression against a dataset."""
    total_rows: int
    visible_rows: int
    filtered_rows: int
    filtered_percentage: float


class RLSDryRunService:
    """Evaluate the supported structured RLS expression subset without SQL execution."""

    _clause_pattern = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*'([^']*)'")

    def is_expression_supported(self, expression: str) -> bool:
        """Whether every clause is a plain `COLUMN = 'literal'` this evaluator understands.

        The evaluator can't parse anything richer (IN, comparisons, function
        calls, CURRENT_ROLE()-style context lookups, parenthesised grouping),
        and silently treats an unsupported clause as "matches nothing" - which
        looks identical to a real zero-visibility result. Callers should
        surface this instead of presenting an unsupported expression's
        preview as trustworthy.
        """
        clauses = re.split(r"\s+(AND|OR)\s+", expression, flags=re.I)
        return all(
            clause.upper() in {"AND", "OR"} or self._clause_pattern.fullmatch(clause.strip())
            for clause in clauses
        )

    def evaluate(
            self,
            rows: Sequence[dict[str, object]],
            expression: str,
            persona: dict[str, object]) -> tuple[list[dict[str, object]], RowDiff]:
        """Execute the evaluate operation."""
        visible = [row for row in rows if self._matches(row, expression, persona)]
        total = len(rows)
        filtered = total - len(visible)
        return visible, RowDiff(
            total, len(visible), filtered, round(filtered / total * 100, 2) if total else 0.0)

    def _matches(self, row: dict[str, object], expression: str, persona: dict[str, object]) -> bool:
        """Execute the matches operation."""
        clauses = re.split(r"\s+(AND|OR)\s+", expression, flags=re.I)
        results: list[bool] = []
        operators: list[str] = []
        for clause in clauses:
            if clause.upper() in {"AND", "OR"}:
                operators.append(clause.upper())
                continue
            match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*'([^']*)'", clause.strip())
            if not match:
                return False
            results.append(
                str(row.get(match.group(1), persona.get(match.group(1)))) == match.group(2))
        if not results:
            return False
        result = results[0]
        for operator, value in zip(operators, results[1:]):
            result = result and value if operator == "AND" else result or value
        return result


class QueryImpactAnalyzer:
    """Analyze the complexity and potential impact of a SQL query."""
    def analyze(self, expression: str) -> dict[str, object]:
        """Execute the analyze operation."""
        upper = expression.upper()
        warnings = []
        if "SELECT" in upper:
            warnings.append(
                "Policy contains a subquery; inspect entitlement-table clustering and statistics")
        if "LIKE" in upper or "REGEXP" in upper:
            warnings.append("Pattern matching may prevent pruning")
        return {"complexity": min(
            100, len(expression) // 2 + expression.count("SELECT") * 20), "warnings": warnings}


class LookupHealthAnalyzer:
    """Analyze the health of a lookup table for RLS or CLS."""
    def analyze(
            self,
            users: Sequence[str],
            entitlements: Sequence[dict[str, str]]) -> dict[str, object]:
        """Execute the analyze operation."""
        known = set(users)
        orphaned = sorted(
            {row["user_id"] for row in entitlements if row.get("user_id") not in known})
        by_user: dict[str, set[str]] = {}
        for row in entitlements:
            by_user.setdefault(row.get("user_id", ""), set()).add(row.get("parent_user_id", ""))
        circular = sorted(user for user, parents in by_user.items() if user and user in parents)
        return {
            "orphaned_user_ids": orphaned,
            "circular_references": circular,
            "healthy": not orphaned and not circular}


class AdvancedMaskingExpressionBuilder:
    """Build advanced masking expressions for supported engines."""
    @staticmethod
    def json_path_mask(value_expression: str, path: str, replacement: str = "MASKED") -> str:
        """Execute the json path mask operation."""
        if not path or not path.replace("_", "").isalnum():
            raise ValueError("Invalid JSON path")
        return f"OBJECT_INSERT({
            value_expression}, '{path}', '{replacement.replace(chr(39), chr(39) * 2)}')"

    @staticmethod
    def noise_addition(value_expression: str, standard_deviation: float) -> str:
        """Execute the noise addition operation."""
        if standard_deviation < 0:
            raise ValueError("standard_deviation must be non-negative")
        return f"{value_expression} + NORMAL(0, {standard_deviation})"

    @staticmethod
    def format_preserving_token(value_expression: str, alphabet: str = "NUMERIC") -> str:
        """Create or render format preserving token."""
        return f"FPE_TOKENIZE({value_expression}, '{alphabet}')"


class TagConflictResolver:
    """Resolve conflicts between multiple tags for the same column."""
    def resolve(
        self, tag_values: Sequence[str], override: Optional[str] = None) -> dict[str, object]:
        """Execute the resolve operation."""
        ranked = TagPriorityService().rank(tag_values)
        selected = override if override in tag_values else (ranked[0][0] if ranked else None)
        return {"selected": selected, "conflict": len(set(tag_values)) > 1, "ranked": ranked}


class CatalogMetadataParser:
    """Parse catalog metadata for columns, policies, and audit events."""
    def parse_column_masks(self, rows: Iterable[dict[str, object]]) -> list[dict[str, object]]:
        """Return parse column masks."""
        return [{"table": row.get("table_name") or row.get(
            "TABLE_NAME"), "column": row.get("column_name") or row.get(
                "COLUMN_NAME"), "policy": row.get("policy_name") or row.get(
                    "POLICY_NAME")} for row in rows]

    def parse_audit_events(self, rows: Iterable[dict[str, object]]) -> list[dict[str, object]]:
        """Return parse audit events."""
        return [{"event_time": row.get("event_time") or row.get(
            "EVENT_TIME"), "user": row.get("user_name") or row.get(
                "USER_NAME"), "action": row.get("action") or row.get(
                    "ACTION")} for row in rows]


class LineageImpactAnalyzer:
    """Analyze the impact of a SQL query on data lineage."""
    _reference = re.compile(r"(?:FROM|JOIN)\s+([A-Za-z_][A-Za-z0-9_.]*)", re.I)

    def dependencies(self, sql: str) -> list[str]:
        """Execute the dependencies operation."""
        return sorted(set(self._reference.findall(sql)))

    def breaking_changes(self, sql: str, column: str) -> list[str]:
        """Execute the breaking changes operation."""
        upper = sql.upper()
        column_upper = column.upper()
        warnings = []
        if re.search(rf"\bGROUP\s+BY[^;]*\b{re.escape(column_upper)}\b", upper):
            warnings.append("Masked column participates in GROUP BY")
        if re.search(rf"\bJOIN\b[^;]*\b{re.escape(column_upper)}\b", upper):
            warnings.append("Masked column participates in JOIN")
        if re.search(rf"\bPRIMARY\s+KEY[^;]*\b{re.escape(column_upper)}\b", upper):
            warnings.append("Masked column participates in PRIMARY KEY")
        return warnings


class ConditionalMaskingBuilder:
    """Build conditional masking expressions for supported engines."""
    _types = {
        "VARCHAR": "VARCHAR",
        "TEXT": "VARCHAR",
        "NUMBER": "NUMBER",
        "INTEGER": "NUMBER",
        "DATE": "DATE"}

    def build(
        self,
        value_expression: str,
        condition: str,
        masked_value: str,
        data_type: str) -> str:
        """Execute the build operation."""
        output_type = self._types.get(data_type.upper())
        if output_type is None:
            raise ValueError(f"Unsupported masking data type: {data_type}")
        return f"IFF({condition}, {value_expression}, {masked_value})::{output_type}"

    def validate_return_type(self, data_type: str, output_type: str) -> bool:
        """Return validate return type."""
        return self._types.get(data_type.upper()) == self._types.get(output_type.upper())


class ProductionExecutionGuard:
    """Guard against executing unapproved changes in production."""
    def assert_allowed(
        self,
        environment: str,
        approved: bool,
        break_glass_ticket: Optional[str] = None) -> None:
        """Execute the assert allowed operation."""
        if environment.upper() == "PRODUCTION" and not approved and not break_glass_ticket:
            raise GovernanceViolationError(
                "Production security changes require approval or a "
                "break-glass ticket.",
                guardrail="PRODUCTION_CHANGE_APPROVAL",
                remediation="Obtain approval, or supply a break-glass ticket.",
                details={"environment": environment},
            )


@dataclass
class BreakGlassRequest:
    """Data class for a break-glass request."""
    request_id: str
    policy_id: str
    ticket_reference: str
    requested_by: str
    expires_at: str
    active: bool = True

    def close(self) -> None:
        """Execute the close operation."""
        self.active = False


class BreakGlassService:
    """Manage break-glass requests for production security changes."""
    def __init__(self) -> None:
        """Initialize the component."""
        self.requests: dict[str, BreakGlassRequest] = {}

    def create(
            self,
            policy_id: str,
            ticket_reference: str,
            requested_by: str,
            expires_at: str) -> BreakGlassRequest:
        """Execute the create operation."""
        if not ticket_reference.strip():
            raise ValueError("Break-glass requests require a ticket reference")
        request = BreakGlassRequest(
            str(len(self.requests) + 1), policy_id, ticket_reference, requested_by, expires_at)
        self.requests[request.request_id] = request
        return request

    def expire(self, now: Optional[datetime] = None) -> list[str]:
        """Execute the expire operation."""
        current = now or datetime.now(timezone.utc)
        expired: list[str] = []
        for request in self.requests.values():
            if request.active and datetime.fromisoformat(request.expires_at) <= current:
                request.close()
                expired.append(request.request_id)
        return expired


class AttestationService:
    """Manage attestation items for security policies."""
    def due_items(
            self,
            policies: Iterable[dict[str, object]],
            now: Optional[datetime] = None,
            notice_days: int = 14) -> list[dict[str, object]]:
        """Execute the due items operation."""
        current = now or datetime.now(timezone.utc)
        due: list[dict[str, object]] = []
        for policy in policies:
            expires_at = policy.get("expires_at")
            if not expires_at:
                continue
            expiry = datetime.fromisoformat(str(expires_at))
            if expiry <= current + timedelta(days=notice_days):
                due.append(
                    {"policy_id": policy.get("policy_id"), "expires_at": str(
                        expires_at), "days_remaining": (expiry - current).days})
        return due


class ComplianceReportService:
    """Generate compliance reports for security policies and reviews."""
    def csv_report(
            self,
            policies: Iterable[dict[str, object]],
            reviews: Iterable[dict[str, object]]) -> str:
        """Execute the csv report operation."""
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["record_type", "id", "state", "owner", "table_or_policy"])
        for policy in policies:
            writer.writerow(
                ["POLICY", policy.get("policy_id"), policy.get("workflow_state"),
                 policy.get("created_by"), policy.get("table_name")])
        for review in reviews:
            writer.writerow(
                ["REVIEW", review.get("review_id"), review.get("state"),
                review.get("submitted_by"), review.get("policy_id")])
        return output.getvalue()

    def compliance_pack(
            self,
            policies: Iterable[dict[str, object]],
            reviews: Iterable[dict[str, object]],
            frameworks: Optional[Sequence[str]] = None) -> dict[str, Any]:
        """Execute the compliance pack operation."""
        supported = ["SOC2", "HIPAA", "GDPR", "ISO27001", "PCI-DSS"]
        selected = [framework for framework in (frameworks or supported) if framework in supported]
        return {"frameworks": selected, "csv": self.csv_report(
            policies, reviews), "record_count": len(list(policies)) + len(list(reviews))}


@dataclass(frozen=True)
class SQLAst:
    """Abstract syntax tree for a SQL statement."""
    statement_type: str
    tables: tuple[str, ...]
    columns: tuple[str, ...]
    operators: tuple[str, ...]


class SQLAstParser:
    """Parse SQL statements into abstract syntax trees."""
    _table = re.compile(r"\b(?:FROM|JOIN|UPDATE|INTO)\s+([A-Za-z_][A-Za-z0-9_.]*)", re.I)
    _operator = re.compile(r"\b(AND|OR|IN|EXISTS|LIKE|=|>)\b", re.I)

    def parse(self, sql: str) -> SQLAst:
        """Execute the parse operation."""
        normalized = sql.strip()
        if not normalized:
            raise ValueError("SQL is required")
        statement_type = normalized.split(None, 1)[0].upper()
        if statement_type not in {"SELECT", "CREATE", "ALTER", "UPDATE", "INSERT", "DELETE"}:
            raise ValueError(f"Unsupported SQL statement: {statement_type}")
        tables = tuple(sorted(set(self._table.findall(normalized))))
        operators = tuple(item.upper() for item in self._operator.findall(normalized))
        columns = tuple(sorted(set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", normalized))))
        return SQLAst(statement_type, tables, columns, operators)

    def structural_diff(self, before: str, after: str) -> dict[str, object]:
        """Execute the structural diff operation."""
        left, right = self.parse(before), self.parse(after)
        return {
            "statement_type_changed": left.statement_type != right.statement_type,
            "added_tables": sorted(set(right.tables) - set(left.tables)),
            "removed_tables": sorted(set(left.tables) - set(right.tables)),
            "added_operators": sorted(set(right.operators) - set(left.operators)),
            "removed_operators": sorted(set(left.operators) - set(right.operators)),
        }

    def validate_engine(self, sql: str, engine: str) -> dict[str, object]:
        """Execute the validate engine operation."""
        ast = self.parse(sql)
        supported = {
            "SNOWFLAKE": {"SELECT", "CREATE", "ALTER"},
            "DATABRICKS": {"SELECT", "CREATE", "ALTER"},
            "POSTGRES": {"SELECT", "CREATE", "ALTER", "UPDATE", "INSERT", "DELETE"}
        }
        allowed = supported.get(engine.upper())
        if allowed is None:
            return {"valid": False, "errors": [f"Unsupported SQL engine: {engine}"]}
        return {
            "valid": ast.statement_type in allowed,
            "errors": [] if ast.statement_type in allowed
            else [f"{ast.statement_type} is not supported for {engine}"]}


class ApprovalChainService:
    """Manage approval chains for security policies."""
    def required_approvals(self, sensitivity: str) -> int:
        """Execute the required approvals operation."""
        return 2 if sensitivity.upper() in {"RESTRICTED", "HIGH", "CRITICAL"} else 1

    def approve(
            self,
            submitter: str,
            approvers: Sequence[str],
            sensitivity: str) -> dict[str, object]:
        """Execute the approve operation."""
        unique = [approver for approver in dict.fromkeys(approvers) if approver != submitter]
        required = self.required_approvals(sensitivity)
        return {"approved": len(unique) >= required, "required": required, "approvers": unique}


class SecurityGapScanner:
    """Scan for security gaps in RLS, CLS, and policy reviews."""
    def scan(
            self,
            rls_tables: Iterable[str],
            cls_columns: Iterable[dict[str, object]],
            bindings: Iterable[dict[str, object]],
            policy_reviews: Iterable[dict[str, object]],
            now: Optional[datetime] = None) -> list[dict[str, object]]:
        """Execute the scan operation."""
        del bindings  # Reserved for tag-coverage checks in the scanner contract.
        protected = set(rls_tables)
        gaps: list[dict[str, object]] = [
            {"asset": f"{column.get('table_name')}.{column.get('column_name')}",
            "reason": "PII column lacks masking rule"} for column in cls_columns
            if column.get("contains_pii") and not column.get("masked")]
        gaps.extend(
            {"asset": table, "reason": "table lacks RLS"} for
            table in sorted({str(column.get("table_name")) for column in cls_columns} - protected))
        current = now or datetime.now(timezone.utc)
        for review in policy_reviews:
            created_at = review.get("created_at")
            if review.get("state") == "DRAFT" \
                and created_at and current - datetime.fromisoformat(
                    str(created_at)) > timedelta(days=14):
                gaps.append(
                    {"asset": review.get("policy_id"), "reason": "draft review older than 14 days"})
        return gaps


class PerformanceEstimator:
    """Estimate latency and credit impact of security policies without execution."""
    def estimate(
            self, baseline_ms: float,
            secured_ms: float,
            baseline_credits: float = 0.0,
            secured_credits: float = 0.0) -> dict[str, float]:
        """Estimate latency and credit impact of security policies without execution."""
        return {
            "latency_ms": round(secured_ms - baseline_ms, 3),
            "latency_percentage": round(
                (secured_ms - baseline_ms) / baseline_ms * 100, 2) if baseline_ms else 0.0,
            "credit_delta": round(secured_credits - baseline_credits, 6)
        }


class TagLineageService:
    """Propagate and remove tags across derived assets."""
    def propagate(
            self,
            source_asset: str,
            derived_assets: Iterable[str],
            bindings: Iterable[dict[str, object]]) -> list[dict[str, object]]:
        """Execute the propagate operation."""
        source_bindings = [
            binding for binding in bindings if binding.get("asset_name") == source_asset]
        return [
            {**binding, "asset_name": derived} for derived in
            derived_assets for binding in source_bindings]

    def remove(
            self,
            asset_name: str,
            confirmed: bool,
            second_confirmation: bool = False,
            audit_logger: Optional[AuditLogger] = None) -> None:
        """Execute the remove operation."""
        if not confirmed or not second_confirmation:
            raise GovernanceViolationError(
                "Tag removal requires two explicit confirmations.",
                guardrail="TAG_REMOVAL_DOUBLE_CONFIRM",
                remediation="Confirm the removal twice to proceed.",
                details={"asset_name": asset_name},
            )
        if audit_logger and hasattr(audit_logger, "log"):
            audit_logger.log(
                action="tag_removal", resource=asset_name, severity="HIGH", confirmation_count=2)


class GovernanceScheduler:
    """Explicit, idempotent scheduler operation suitable for cron/Celery calls."""

    def run(
            self,
            policies: Iterable[dict[str, object]],
            reviews: Iterable[dict[str, object]],
            now: Optional[datetime] = None) -> dict[str, object]:
        """Execute the run operation."""
        current = now or datetime.now(timezone.utc)
        return {
            "run_at": current.isoformat(),
            "draft_gaps": SecurityGapScanner().scan([], [], [], reviews, current),
            "attestations": AttestationService().due_items(policies, current)}


class LookupViewWrapper:
    """Wraps the creation of secure and materialized views for supported engines."""
    def create_secure_view(self, view_name: str, source_table: str) -> str:
        """Create or render create secure view."""
        return f"CREATE OR REPLACE SECURE VIEW {view_name} AS SELECT * FROM {source_table};"

    def create_materialized_view(self, view_name: str, source_table: str) -> str:
        """Create or render create materialized view."""
        return f"CREATE OR REPLACE MATERIALIZED VIEW {view_name} AS SELECT * FROM {source_table};"
