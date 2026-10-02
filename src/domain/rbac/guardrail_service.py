"""Guardrail Service - Define and enforce RBAC guardrails with validation and transaction safety"""

from dataclasses import dataclass, field
from typing import Any, List, Optional, Dict
from enum import Enum
from datetime import datetime, timezone
import fnmatch
from src.domain.core.contracts import Result, AuditLogger
from src.domain.rbac.contracts import RoleRepository
from src.domain.core.exceptions import AppError


class RuleOperator(str, Enum):
    """Comparison operators for guardrail rules"""
    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    IN = "in"
    NOT_IN = "not_in"
    CONTAINS = "contains"
    NOT_CONTAINS = "not_contains"
    STARTS_WITH = "starts_with"
    ENDS_WITH = "ends_with"


class RuleSeverity(str, Enum):
    """Severity levels for guardrail violations"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    WARNING = "warning"


class RuleAction(str, Enum):
    """Actions to take when rule is violated"""
    BLOCK = "block"
    WARN = "warn"
    AUDIT = "audit"
    AUTO_REVOKE = "auto_revoke"


@dataclass
class GuardrailRule:
    """Guardrail rule definition"""
    rule_id: str
    name: str
    description: str
    rule_type: str  # e.g., "role_scope", "privilege", "user_pattern", "expiration"
    enabled: bool = True
    condition: Dict[str, Any] = field(default_factory=dict)
    action: RuleAction = RuleAction.WARN
    severity: RuleSeverity = RuleSeverity.MEDIUM
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    created_by: Optional[str] = None
    tags: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "rule_id": self.rule_id,
            "name": self.name,
            "description": self.description,
            "rule_type": self.rule_type,
            "enabled": self.enabled,
            "condition": self.condition,
            "action": self.action.value,
            "severity": self.severity.value,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "created_by": self.created_by,
            "tags": self.tags,
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'GuardrailRule':
        """Create from dictionary"""
        return GuardrailRule(
            rule_id=data.get("rule_id", ""),
            name=data.get("name", ""),
            description=data.get("description", ""),
            rule_type=data.get("rule_type", ""),
            enabled=data.get("enabled", True),
            condition=data.get("condition", {}),
            action=RuleAction(data.get("action", "warn")),
            severity=RuleSeverity(data.get("severity", "medium")),
            created_at=data.get("created_at", datetime.now(timezone.utc).isoformat()),
            updated_at=data.get("updated_at", datetime.now(timezone.utc).isoformat()),
            created_by=data.get("created_by"),
            tags=data.get("tags", []),
        )


@dataclass
class RuleViolation:
    """A rule violation finding"""
    violation_id: str
    rule_id: str
    rule_name: str
    severity: RuleSeverity
    subject: str  # role name, user name, etc.
    subject_type: str  # "role", "user", "grant", etc.
    description: str
    details: Dict[str, Any]
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    resolved: bool = False
    resolution: Optional[str] = None


class GuardrailService:
    """Service for managing guardrail rules and validating against them"""

    def __init__(
        self,
        role_repository: RoleRepository,
        audit_logger: Optional[AuditLogger] = None,
    ):
        """Initialize the component."""
        self.role_repo = role_repository
        self.audit = audit_logger
        self.rules: Dict[str, GuardrailRule] = {}
        self.violations: Dict[str, RuleViolation] = {}

    def create_rule(self, rule: GuardrailRule) -> Result[GuardrailRule]:
        """
        Create a new guardrail rule with validation.

        Transaction-safe: validates rule before creation.
        """
        try:
            # Validate rule
            errors = self._validate_rule(rule)
            if errors:
                if self.audit:
                    self.audit.log_failure("CREATE_GUARDRAIL_RULE", rule.rule_id, errors)
                return Result.fail(errors)

            # Check if rule ID already exists
            if rule.rule_id in self.rules:
                msg = f"Rule with ID {rule.rule_id} already exists"
                if self.audit:
                    self.audit.log_failure("CREATE_GUARDRAIL_RULE", rule.rule_id, [msg])
                return Result.fail([msg])

            # Store rule
            self.rules[rule.rule_id] = rule

            if self.audit:
                self.audit.log_success(
                    "CREATE_GUARDRAIL_RULE",
                    rule.rule_id,
                    {
                        "name": rule.name,
                        "rule_type": rule.rule_type,
                        "severity": rule.severity.value,
                    }
                )

            return Result.ok(rule)

        except AppError as e:
            msg = f"Failed to create guardrail rule: {str(e)}"
            if self.audit:
                self.audit.log_failure("CREATE_GUARDRAIL_RULE", rule.rule_id, [msg])
            return Result.fail([msg])

    def get_rule(self, rule_id: str) -> Optional[GuardrailRule]:
        """Get a specific guardrail rule"""
        return self.rules.get(rule_id)

    def list_rules(self, enabled_only: bool = False) -> List[GuardrailRule]:
        """List all guardrail rules, optionally filtered to enabled only"""
        rules = list(self.rules.values())
        if enabled_only:
            rules = [r for r in rules if r.enabled]
        return sorted(rules, key=lambda r: r.created_at)

    def update_rule(self, rule_id: str, updates: Dict[str, Any]) -> Result[GuardrailRule]:
        """
        Update a guardrail rule with validation.

        Transaction-safe: validates updates before applying.
        """
        try:
            if rule_id not in self.rules:
                msg = f"Rule {rule_id} not found"
                if self.audit:
                    self.audit.log_failure("UPDATE_GUARDRAIL_RULE", rule_id, [msg])
                return Result.fail([msg])

            current_rule = self.rules[rule_id]

            # Apply updates
            updated_data = current_rule.to_dict()
            updated_data.update(updates)
            updated_data["updated_at"] = datetime.now(timezone.utc).isoformat()

            # Validate updated rule
            updated_rule = GuardrailRule.from_dict(updated_data)
            errors = self._validate_rule(updated_rule)
            if errors:
                if self.audit:
                    self.audit.log_failure("UPDATE_GUARDRAIL_RULE", rule_id, errors)
                return Result.fail(errors)

            # Store updated rule
            self.rules[rule_id] = updated_rule

            if self.audit:
                self.audit.log_success(
                    "UPDATE_GUARDRAIL_RULE",
                    rule_id,
                    {"updates": updates}
                )

            return Result.ok(updated_rule)

        except AppError as e:
            msg = f"Failed to update guardrail rule: {str(e)}"
            if self.audit:
                self.audit.log_failure("UPDATE_GUARDRAIL_RULE", rule_id, [msg])
            return Result.fail([msg])

    def delete_rule(self, rule_id: str) -> Result[bool]:
        """Delete a guardrail rule"""
        try:
            if rule_id not in self.rules:
                msg = f"Rule {rule_id} not found"
                if self.audit:
                    self.audit.log_failure("DELETE_GUARDRAIL_RULE", rule_id, [msg])
                return Result.fail([msg])

            del self.rules[rule_id]

            if self.audit:
                self.audit.log_success("DELETE_GUARDRAIL_RULE", rule_id)

            return Result.ok(True)

        except AppError as e:
            msg = f"Failed to delete guardrail rule: {str(e)}"
            if self.audit:
                self.audit.log_failure("DELETE_GUARDRAIL_RULE", rule_id, [msg])
            return Result.fail([msg])

    def validate_role(self, role_name: str) -> List[RuleViolation]:
        """
        Validate a role against all enabled guardrail rules.

        Transaction-safe: read-only operation.
        """
        try:
            violations: List[RuleViolation] = []

            # Get the role
            role = self.role_repo.find_by_name(role_name)
            if not role:
                return violations

            # Check against each enabled rule
            for rule in self.list_rules(enabled_only=True):
                rule_violations = self._evaluate_rule(rule, role)
                violations.extend(rule_violations)

            return violations

        except AppError as e:
            print(f"Error validating role {role_name}: {str(e)}")
            return []

    def validate_all_roles(self) -> List[RuleViolation]:
        """
        Validate all roles against guardrail rules.

        Transaction-safe: read-only operation.
        """
        try:
            all_roles = self.role_repo.find_all()
            violations = []

            for role in all_roles:
                for rule in self.list_rules(enabled_only=True):
                    rule_violations = self._evaluate_rule(rule, role)
                    violations.extend(rule_violations)

            return sorted(violations, key=lambda v: v.created_at, reverse=True)

        except AppError as e:
            print(f"Error validating all roles: {str(e)}")
            return []

    def _evaluate_rule(self, rule: GuardrailRule, role: Any) -> List[RuleViolation]:
        """Evaluate a rule against a role and return violations"""
        violations = []

        try:
            if rule.rule_type == "role_scope":
                violations = self._check_role_scope_rule(rule, role)
            elif rule.rule_type == "privilege":
                violations = self._check_privilege_rule(rule, role)
            elif rule.rule_type == "user_pattern":
                violations = self._check_user_pattern_rule(rule, role)
            elif rule.rule_type == "expiration":
                violations = self._check_expiration_rule(rule, role)
            elif rule.rule_type == "custom":
                violations = self._check_custom_rule(rule, role)

        except AppError as e:
            print(f"Error evaluating rule {rule.rule_id}: {str(e)}")

        return violations

    def _check_role_scope_rule(self, rule: GuardrailRule, role: Any) -> List[RuleViolation]:
        """Check role scope guardrail rule"""
        violations = []
        condition = rule.condition

        allowed_scopes = condition.get("allowed_scopes", [])
        if allowed_scopes and role.role_scope not in allowed_scopes:
            violation = RuleViolation(
                violation_id=f"{rule.rule_id}:{role.role_name}",
                rule_id=rule.rule_id,
                rule_name=rule.name,
                severity=rule.severity,
                subject=role.role_name,
                subject_type="role",
                description=f"Role scope '{role.role_scope}' not in allowed list: {allowed_scopes}",
                details={
                    "current_scope": role.role_scope,
                    "allowed_scopes": allowed_scopes,
                },
            )
            violations.append(violation)

        return violations

    def _check_privilege_rule(self, rule: GuardrailRule, role: Any) -> List[RuleViolation]:
        """Check privilege guardrail rule"""
        violations: List[RuleViolation] = []
        configured_privileges = getattr(role, "privileges", None)
        if configured_privileges is None:
            configured_privileges = getattr(role, "grants", [])

        privileges = {
            item.get("privilege", item.get("PRIVILEGE", ""))
            if isinstance(item, dict) else str(item)
            for item in configured_privileges
        }
        privileges = {privilege.upper() for privilege in privileges if privilege}
        condition = rule.condition
        required = {str(p).upper() for p in condition.get("required_privileges", [])}
        forbidden = {str(p).upper() for p in condition.get("forbidden_privileges", [])}
        missing = required - privileges
        prohibited = forbidden & privileges

        if missing or prohibited:
            violations.append(RuleViolation(
                violation_id=f"{rule.rule_id}:{role.role_name}",
                rule_id=rule.rule_id,
                rule_name=rule.name,
                severity=rule.severity,
                subject=role.role_name,
                subject_type="role",
                description="Role privileges do not satisfy the guardrail",
                details={
                    "missing_privileges": sorted(missing),
                    "forbidden_privileges": sorted(prohibited),
                    "current_privileges": sorted(privileges),
                },
            ))
        return violations

    def _check_user_pattern_rule(self, rule: GuardrailRule, role: Any) -> List[RuleViolation]:
        """Check user pattern guardrail rule"""
        violations = []
        condition = rule.condition

        # Check role name pattern
        pattern = condition.get("name_pattern")
        if pattern and not self._matches_pattern(role.role_name, pattern):
            violation = RuleViolation(
                violation_id=f"{rule.rule_id}:{role.role_name}",
                rule_id=rule.rule_id,
                rule_name=rule.name,
                severity=rule.severity,
                subject=role.role_name,
                subject_type="role",
                description=(
                    f"Role name '{role.role_name}' does not match required pattern: {pattern}"
                ),
                details={
                    "current_name": role.role_name,
                    "required_pattern": pattern,
                },
            )
            violations.append(violation)

        return violations

    def _check_expiration_rule(self, rule: GuardrailRule, role: Any) -> List[RuleViolation]:
        """Check expiration guardrail rule"""
        violations = []
        condition = rule.condition

        require_expiration = condition.get("require_expiration", False)
        if require_expiration and not hasattr(role, 'expiration_date'):
            violation = RuleViolation(
                violation_id=f"{rule.rule_id}:{role.role_name}",
                rule_id=rule.rule_id,
                rule_name=rule.name,
                severity=rule.severity,
                subject=role.role_name,
                subject_type="role",
                description=f"Role '{role.role_name}' is missing required expiration date",
                details={
                    "role_name": role.role_name,
                    "requirement": "expiration_date",
                },
            )
            violations.append(violation)

        return violations

    def _check_custom_rule(self, rule: GuardrailRule, role: Any) -> List[RuleViolation]:
        """Check custom guardrail rule"""
        violations: List[RuleViolation] = []
        condition = rule.condition
        attribute = condition.get("attribute")
        if not attribute or "expected" not in condition:
            return violations

        actual = getattr(role, attribute, None)
        expected = condition["expected"]
        operator = condition.get("operator", "equals")
        checks = {
            "equals": actual == expected,
            "not_equals": actual != expected,
            "in": actual in expected,
            "not_in": actual not in expected,
            "contains": expected in actual,
        }
        matches = checks.get(operator)
        if matches is False:
            violations.append(RuleViolation(
                violation_id=f"{rule.rule_id}:{role.role_name}",
                rule_id=rule.rule_id,
                rule_name=rule.name,
                severity=rule.severity,
                subject=role.role_name,
                subject_type="role",
                description=f"Role attribute '{attribute}' does not satisfy the guardrail",
                details={"attribute": attribute, "actual": actual, "expected": expected},
            ))
        return violations

    def _matches_pattern(self, text: str, pattern: str) -> bool:
        """Simple pattern matching (wildcard support)"""
        return fnmatch.fnmatch(text, pattern)

    def _validate_rule(self, rule: GuardrailRule) -> List[str]:
        """Validate guardrail rule"""
        errors = []

        if not rule.rule_id:
            errors.append("rule_id is required")

        if not rule.name:
            errors.append("name is required")

        if not rule.rule_type:
            errors.append("rule_type is required")

        valid_types = ["role_scope", "privilege", "user_pattern", "expiration", "custom"]
        if rule.rule_type not in valid_types:
            errors.append(f"rule_type must be one of: {', '.join(valid_types)}")

        if not isinstance(rule.condition, dict):
            errors.append("condition must be a dictionary")

        return errors

    def get_violations(
        self,
        rule_id: Optional[str] = None,
        unresolved_only: bool = True,
    ) -> List[RuleViolation]:
        """Get violations, optionally filtered by rule or resolution status"""
        violations = list(self.violations.values())

        if rule_id:
            violations = [v for v in violations if v.rule_id == rule_id]

        if unresolved_only:
            violations = [v for v in violations if not v.resolved]

        return sorted(violations, key=lambda v: v.created_at, reverse=True)

    def resolve_violation(self, violation_id: str, resolution: str) -> Result[RuleViolation]:
        """Mark a violation as resolved"""
        try:
            if violation_id not in self.violations:
                msg = f"Violation {violation_id} not found"
                if self.audit:
                    self.audit.log_failure("RESOLVE_VIOLATION", violation_id, [msg])
                return Result.fail([msg])

            violation = self.violations[violation_id]
            violation.resolved = True
            violation.resolution = resolution

            if self.audit:
                self.audit.log_success(
                    "RESOLVE_VIOLATION",
                    violation_id,
                    {"resolution": resolution}
                )

            return Result.ok(violation)

        except AppError as e:
            msg = f"Failed to resolve violation: {str(e)}"
            if self.audit:
                self.audit.log_failure("RESOLVE_VIOLATION", violation_id, [msg])
            return Result.fail([msg])
