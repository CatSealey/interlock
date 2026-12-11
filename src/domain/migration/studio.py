"""Migration Studio service: assessment, import/normalise, planning, staged
execution, cleanup and post-migration validation for legacy RBAC estates.

Design notes
------------
* The service is **stateless**. Mappings travel with each request; progress is
  derived from the live provider state (do the target roles exist yet?) rather
  than from a stored "executing" flag that could drift from reality.
* Everything that mutates the provider goes through the RBAC execution gateway
  and defaults to a dry run. Real execution requires ``confirm=True``.
* Every identifier is validated (``validate_identifier``) before it is placed in
  a statement preview or handed to the gateway.
* The gateway reports failure as ``False`` (and silently skips cycle grants), so
  this service pre-checks cycles itself and treats ``False`` as a hard failure.
"""

from __future__ import annotations

import csv
import io
import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from src.domain.core.contracts import AuditLogger
from src.domain.core.exceptions import (
    AppError,
    ConflictError,
    OperationFailedError,
    ValidationError,
)
from src.domain.migration.validators import MigrationValidator
from src.infrastructure.sql_identifiers import validate_identifier

SYSTEM_ROLES = frozenset(
    {"ACCOUNTADMIN", "SECURITYADMIN", "USERADMIN", "SYSADMIN", "PUBLIC", "ORGADMIN"}
)
TARGET_PREFIXES = ("FR_", "AR_", "SR_")
MAX_UPLOAD_BYTES = 1024 * 1024
MAX_ROWS = 5000
ALLOWED_UPLOAD_SUFFIXES = (".csv", ".json", ".txt")

_LEGACY_PREFIXES = ("LEGACY_", "OLD_")
_ENV_SUFFIX = re.compile(r"_(PROD|PRD|DEV|TEST|UAT|STG|QA)$")

PHASE_DEFS: dict[int, tuple[str, str]] = {
    1: ("Create target roles", "LOW"),
    2: ("Build target hierarchy", "MEDIUM"),
    3: ("Link legacy roles under targets", "MEDIUM"),
}


# ---------------------------------------------------------------------------
# Data shapes
# ---------------------------------------------------------------------------

@dataclass
class RoleMapping:
    """Legacy role -> InterLock target role (legacy may be empty for blueprints)."""
    target_role: str
    legacy_role: str | None = None
    parent_role: str | None = None  # target or legacy name of the parent


@dataclass
class Statement:
    """One previewable/executable provider statement."""
    phase: int
    action: str  # CREATE_ROLE | GRANT_ROLE | DROP_ROLE
    sql: str
    args: tuple[str, ...]
    status: str = "PENDING"  # PENDING | SKIPPED | SUCCEEDED | FAILED | PREVIEW
    detail: str | None = None


@dataclass
class Conflict:
    """A problem that blocks or warns about a plan."""
    severity: str  # ERROR | WARNING
    code: str
    message: str
    items: list[str] = field(default_factory=list)


@dataclass
class AssessmentReport:
    """Live scan of the provider's role estate."""
    total_roles: int
    system_roles: int
    conforming_roles: int
    non_conforming_roles: list[str]
    hierarchy_edges: int
    cycles: list[str]
    orphan_roles: list[str]
    normalization_score: float
    findings: list[Conflict]
    warnings: list[str]


@dataclass
class ImportPreview:
    """Normalised mappings built from an upload or the live environment."""
    source: str
    mappings: list[RoleMapping]
    row_errors: list[str]
    conflicts: list[Conflict]
    total_rows: int


@dataclass
class PlanPreview:
    """Generated plan: phases of statements plus blocking conflicts."""
    phases: list[dict[str, Any]]
    conflicts: list[Conflict]
    blocked: bool
    total_statements: int
    statements: list[Statement] = field(default_factory=list)


@dataclass
class PhaseExecution:
    """Outcome of previewing or executing one phase."""
    phase: int
    title: str
    dry_run: bool
    executed: bool
    succeeded: int
    failed: int
    skipped: int
    statements: list[Statement]
    message: str


@dataclass
class CleanupCandidate:
    """A legacy role that is eligible (or not) for removal."""
    legacy_role: str
    target_role: str
    eligible: bool
    reason: str


@dataclass
class ValidationCheck:
    """One post-migration check."""
    check_type: str
    passed: bool
    detail: str
    items: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------

def normalize_role_name(legacy: str, prefix: str = "FR_") -> str:
    """Derive an InterLock role name from a legacy one (best effort, upper-case)."""
    name = re.sub(r"[^A-Za-z0-9_$]+", "_", (legacy or "").strip()).strip("_").upper()
    for pre in _LEGACY_PREFIXES + TARGET_PREFIXES:
        if name.startswith(pre) and len(name) > len(pre):
            name = name[len(pre):]
            break
    name = _ENV_SUFFIX.sub("", name)
    name = re.sub(r"_+", "_", name).strip("_")
    return f"{prefix}{name}" if name else ""


def _is_conforming(name: str) -> bool:
    return name.upper().startswith(TARGET_PREFIXES)


def _find_cycles(graph: Mapping[str, Sequence[str]]) -> list[str]:
    return MigrationValidator.detect_cycles({k: list(v) for k, v in graph.items()})


def parse_legacy_upload(filename: str, content: bytes) -> list[dict[str, str]]:
    """Parse an uploaded CSV / JSON / TXT file into ``{legacy_role, parent_role}`` rows.

    Raises :class:`ValidationError` for bad type, size, encoding or shape.
    """
    name = (filename or "").lower()
    if not name.endswith(ALLOWED_UPLOAD_SUFFIXES):
        raise ValidationError(
            f"Unsupported file type. Allowed: {', '.join(ALLOWED_UPLOAD_SUFFIXES)}")
    if len(content) > MAX_UPLOAD_BYTES:
        raise ValidationError(f"File exceeds the {MAX_UPLOAD_BYTES // 1024} KiB limit")
    if not content.strip():
        raise ValidationError("The uploaded file is empty")
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValidationError("File must be UTF-8 encoded text") from exc

    rows: list[dict[str, str]] = []
    if name.endswith(".json"):
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValidationError(f"Invalid JSON: {exc.msg}") from exc
        if not isinstance(data, list):
            raise ValidationError("JSON must be a list of role names or objects")
        for item in data:
            if isinstance(item, str):
                rows.append({"legacy_role": item, "parent_role": ""})
            elif isinstance(item, dict):
                rows.append({
                    "legacy_role": str(item.get("legacy_role") or item.get("role") or ""),
                    "parent_role": str(item.get("parent_role") or item.get("parent") or ""),
                })
            else:
                raise ValidationError("JSON entries must be strings or objects")
    elif name.endswith(".csv"):
        reader = csv.DictReader(io.StringIO(text))
        fields = [f.strip().lower() for f in (reader.fieldnames or [])]
        key = next((f for f in ("legacy_role", "role", "role_name", "name") if f in fields), None)
        if key is None:
            raise ValidationError(
                "CSV needs a header with a 'legacy_role' (or role/role_name/name) column")
        pkey = next((f for f in ("parent_role", "parent") if f in fields), None)
        for raw in reader:
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items()}
            rows.append(
                {"legacy_role": row.get(key, ""), "parent_role": row.get(pkey, "") if pkey else ""}
            )
    else:
        for line in text.splitlines():
            if line.strip() and not line.strip().startswith("#"):
                rows.append({"legacy_role": line.strip(), "parent_role": ""})

    if len(rows) > MAX_ROWS:
        raise ValidationError(f"Too many rows (max {MAX_ROWS})")
    return rows


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------

class MigrationStudioService:
    """Orchestrates the Migration Studio workflows over an RBAC execution gateway."""

    def __init__(self, executor: Any, audit_logger: AuditLogger) -> None:
        self.executor = executor
        self.audit_logger = audit_logger

    # -- live state ---------------------------------------------------------

    def _protected(self) -> set[str]:
        return set(SYSTEM_ROLES) | {
            r.upper() for r in getattr(self.executor, "PROTECTED_ROLES", set())}

    def _live_roles(self) -> set[str]:
        return {r.upper() for r in self.executor.get_provider_roles()}

    def _live_hierarchy(self) -> dict[str, list[str]]:
        """parent -> [children] (a parent inherits its children)."""
        return {
            p.upper(): [c.upper() for c in cs]
            for p, cs in self.executor.get_actual_role_hierarchy().items()}

    # -- assessment ---------------------------------------------------------

    def assess(self) -> AssessmentReport:
        """Scan the live role estate. Read-only."""
        roles = self._live_roles()
        hierarchy = self._live_hierarchy()
        protected = self._protected()
        warnings: list[str] = []
        if not roles:
            warnings.append(
                "The provider returned no roles. The connection may be unavailable "
                "or the current role may lack visibility; results are empty, not zero-risk.")

        custom = sorted(r for r in roles if r not in protected)
        conforming = [r for r in custom if _is_conforming(r)]
        non_conforming = [r for r in custom if not _is_conforming(r)]
        children = {c for cs in hierarchy.values() for c in cs}
        parents = {p for p, cs in hierarchy.items() if cs}
        orphans = [r for r in custom if r not in children and r not in parents]
        edges = sum(len(cs) for cs in hierarchy.values())
        cycles = _find_cycles(hierarchy)
        score = round(len(conforming) / len(custom) * 100, 1) if custom else 0.0

        findings: list[Conflict] = []
        if non_conforming:
            findings.append(Conflict(
                "WARNING", "NON_CONFORMING_NAMES",
                f"{len(non_conforming)} custom role(s) do not use an "
                f"{'/'.join(TARGET_PREFIXES)} prefix and need functional mapping.",
                non_conforming[:50]))
        if cycles:
            findings.append(
                Conflict(
                    "ERROR",
                    "CYCLIC_INHERITANCE",
                    f"{len(cycles)} cyclic role inheritance(s) detected.",
                    cycles[:50],
                )
            )
        if orphans:
            findings.append(Conflict(
                "WARNING", "ORPHAN_ROLES",
                f"{len(orphans)} custom role(s) have no parent and no children in the hierarchy.",
                orphans[:50]))
        return AssessmentReport(
            total_roles=len(roles), system_roles=len(roles & protected),
            conforming_roles=len(conforming), non_conforming_roles=non_conforming,
            hierarchy_edges=edges, cycles=cycles, orphan_roles=orphans,
            normalization_score=score, findings=findings, warnings=warnings)

    # -- import / normalise -------------------------------------------------

    def preview_from_rows(
        self, rows: list[dict[str, str]], target_prefix: str, source: str,
    ) -> ImportPreview:
        """Normalise legacy rows into mappings and detect conflicts. No writes."""
        if target_prefix not in TARGET_PREFIXES:
            raise ValidationError(f"target_prefix must be one of {', '.join(TARGET_PREFIXES)}")
        protected = self._protected()
        mappings: list[RoleMapping] = []
        errors: list[str] = []
        seen_legacy: set[str] = set()
        for i, row in enumerate(rows, start=1):
            legacy = (row.get("legacy_role") or "").strip()
            parent = (row.get("parent_role") or "").strip() or None
            try:
                validate_identifier(legacy, "legacy role")
                if parent:
                    validate_identifier(parent, "parent role")
            except ValueError as exc:
                errors.append(f"Row {i}: {exc}")
                continue
            if legacy.upper() in protected:
                errors.append(f"Row {i}: {legacy} is a protected system role")
                continue
            if legacy.upper() in seen_legacy:
                errors.append(f"Row {i}: duplicate legacy role {legacy}")
                continue
            seen_legacy.add(legacy.upper())
            target = normalize_role_name(legacy, target_prefix)
            if not target:
                errors.append(f"Row {i}: could not derive a target name for {legacy}")
                continue
            mappings.append(RoleMapping(
                target_role=target, legacy_role=legacy.upper(),
                parent_role=parent.upper() if parent else None))
        return ImportPreview(
            source=source, mappings=mappings, row_errors=errors,
            conflicts=self._mapping_conflicts(mappings), total_rows=len(rows))

    def preview_from_live(self, target_prefix: str) -> ImportPreview:
        """Build mappings from non-conforming custom roles in the live estate."""
        protected = self._protected()
        hierarchy = self._live_hierarchy()
        parent_of: dict[str, str] = {}
        for p, cs in hierarchy.items():
            for c in cs:
                parent_of.setdefault(c, p)
        rows = [
            {"legacy_role": r, "parent_role": parent_of.get(r, "")}
            for r in sorted(self._live_roles())
            if r not in protected and not _is_conforming(r)]
        return self.preview_from_rows(rows, target_prefix, "live")

    def _mapping_conflicts(self, mappings: Sequence[RoleMapping]) -> list[Conflict]:
        conflicts: list[Conflict] = []
        protected = self._protected()
        by_target: dict[str, list[str]] = {}
        invalid: list[str] = []
        for m in mappings:
            try:
                validate_identifier(m.target_role, "target role")
                if m.legacy_role:
                    validate_identifier(m.legacy_role, "legacy role")
                if m.parent_role:
                    validate_identifier(m.parent_role, "parent role")
            except ValueError as exc:
                invalid.append(str(exc))
                continue
            by_target.setdefault(m.target_role.upper(), []).append(m.legacy_role or "(new)")
            if m.target_role.upper() in protected:
                conflicts.append(Conflict(
                    "ERROR", "PROTECTED_TARGET",
                    f"{m.target_role} is a protected system role", [m.target_role]))
            if not _is_conforming(m.target_role):
                conflicts.append(Conflict(
                    "WARNING", "NON_CONFORMING_TARGET",
                    f"{m.target_role} does not use an {'/'.join(TARGET_PREFIXES)} prefix",
                    [m.target_role]))
        if invalid:
            conflicts.append(
                Conflict("ERROR", "INVALID_IDENTIFIER", "Invalid identifiers", invalid)
            )
        for target, sources in by_target.items():
            if len(sources) > 1:
                conflicts.append(Conflict(
                    "ERROR", "NAMING_COLLISION",
                    f"{len(sources)} legacy roles map to {target}", sources))
        graph = self._planned_graph(mappings)
        for cyc in _find_cycles(graph):
            conflicts.append(Conflict("ERROR", "CYCLE", cyc, []))
        return conflicts

    # -- planning -----------------------------------------------------------

    def _resolve_parent(self, m: RoleMapping, mappings: Sequence[RoleMapping]) -> str | None:
        if not m.parent_role:
            return None
        p = m.parent_role.upper()
        for other in mappings:
            if other.legacy_role and other.legacy_role.upper() == p:
                return other.target_role.upper()
        return p

    def _planned_graph(self, mappings: Sequence[RoleMapping]) -> dict[str, list[str]]:
        graph: dict[str, list[str]] = {}
        for m in mappings:
            parent = self._resolve_parent(m, mappings)
            if parent:
                graph.setdefault(parent, []).append(m.target_role.upper())
        return graph

    def build_plan(self, mappings: Sequence[RoleMapping]) -> PlanPreview:
        """Generate the phased statement list. Reads live state; writes nothing."""
        if not mappings:
            raise ValidationError("At least one mapping is required")
        conflicts = self._mapping_conflicts(mappings)
        blocked = any(c.severity == "ERROR" for c in conflicts)
        live_roles = self._live_roles()
        live_h = self._live_hierarchy()

        # Combined graph (live + planned) cycle check
        combined: dict[str, list[str]] = {k: list(v) for k, v in live_h.items()}
        for m in mappings:
            if m.legacy_role:
                combined.setdefault(m.target_role.upper(), []).append(m.legacy_role.upper())
        for k, v in self._planned_graph(mappings).items():
            combined.setdefault(k, []).extend(v)
        if not blocked:
            for cyc in _find_cycles(combined):
                conflicts.append(Conflict("ERROR", "CYCLE", f"{cyc} (after applying plan)", []))
                blocked = True

        statements: list[Statement] = []
        if not any(c.code == "INVALID_IDENTIFIER" for c in conflicts):
            statements = self._statements(mappings, live_roles, live_h)
        phases = []
        for n, (title, risk) in PHASE_DEFS.items():
            stmts = [s for s in statements if s.phase == n]
            phases.append({
                "phase": n, "title": title, "risk_level": risk,
                "statements": [self._stmt_dict(s) for s in stmts],
                "pending": sum(1 for s in stmts if s.status == "PENDING"),
                "skipped": sum(1 for s in stmts if s.status == "SKIPPED"),
            })
        return PlanPreview(
            phases=phases, conflicts=conflicts, blocked=blocked,
            total_statements=len(statements), statements=statements)

    @staticmethod
    def _stmt_dict(s: Statement) -> dict[str, Any]:
        return {"phase": s.phase, "action": s.action, "sql": s.sql,
                "status": s.status, "detail": s.detail}

    def _statements(
        self, mappings: Sequence[RoleMapping], live_roles: set[str],
        live_h: dict[str, list[str]],
    ) -> list[Statement]:
        out: list[Statement] = []
        seen: set[tuple[str, tuple[str, ...]]] = set()

        def add(
            phase: int, action: str, sql: str, args: tuple[str, ...], skip: str | None
        ) -> None:
            key = (action, args)
            if key in seen:
                return
            seen.add(key)
            out.append(Statement(phase, action, sql, args,
                                 "SKIPPED" if skip else "PENDING", skip))

        for m in mappings:
            t = validate_identifier(m.target_role).upper()
            add(1, "CREATE_ROLE", f"CREATE ROLE IF NOT EXISTS {t}", (t,),
                "Already exists" if t in live_roles else None)
        for m in mappings:
            t = m.target_role.upper()
            parent = self._resolve_parent(m, mappings)
            if parent:
                validate_identifier(parent)
                add(2, "GRANT_ROLE", f"GRANT ROLE {t} TO ROLE {parent}", (parent, t),
                    "Grant already present" if t in live_h.get(parent, []) else None)
        for m in mappings:
            if m.legacy_role:
                t, lg = m.target_role.upper(), validate_identifier(m.legacy_role).upper()
                add(3, "GRANT_ROLE", f"GRANT ROLE {lg} TO ROLE {t}", (t, lg),
                    "Grant already present" if lg in live_h.get(t, [])
                    else ("Legacy role does not exist" if lg not in live_roles else None))
        return out

    # -- staged execution ---------------------------------------------------

    def execute_phase(
        self, mappings: Sequence[RoleMapping], phase: int, dry_run: bool = True,
        confirm: bool = False, actor: str = "SYSTEM",
    ) -> PhaseExecution:
        """Preview (default) or execute a single phase."""
        if phase not in PHASE_DEFS:
            raise ValidationError(f"Unknown phase {phase}; valid phases: {sorted(PHASE_DEFS)}")
        plan = self.build_plan(mappings)
        title = PHASE_DEFS[phase][0]
        stmts = [s for s in plan.statements if s.phase == phase]

        if dry_run:
            for s in stmts:
                if s.status == "PENDING":
                    s.status = "PREVIEW"
            return PhaseExecution(
                phase, title, True, False, 0, 0,
                sum(1 for s in stmts if s.status == "SKIPPED"), stmts,
                "Dry run - nothing was executed." + (
                    " Plan has blocking conflicts." if plan.blocked else ""))

        if not confirm:
            raise ValidationError("Execution requires confirm=true; no changes were made")
        if plan.blocked:
            raise ConflictError(
                "Plan has blocking conflicts; resolve them before executing",
                details={"conflicts": [c.message for c in plan.conflicts if c.severity == "ERROR"]})
        if phase > 1:
            missing = sorted(
                {m.target_role.upper() for m in mappings} - self._live_roles())
            if missing:
                raise ConflictError(
                    f"Phase {phase} requires phase 1 to be complete; "
                    f"{len(missing)} target role(s) do not exist yet",
                    details={"missing_roles": missing[:50]})

        succeeded = failed = 0
        for s in stmts:
            if s.status == "SKIPPED":
                continue
            ok = False
            try:
                if s.action == "CREATE_ROLE":
                    ok = bool(self.executor.create_account_role(
                        s.args[0], "Created by InterLock Migration Studio"))
                else:
                    ok = bool(self.executor.grant_role_to_role(s.args[0], s.args[1]))
            except AppError as exc:
                s.detail = exc.message
            s.status = "SUCCEEDED" if ok else "FAILED"
            if ok:
                succeeded += 1
            else:
                failed += 1
                s.detail = s.detail or "Provider rejected the statement"
                break  # staged: stop at first failure
        self.audit_logger.log(
            action="MIGRATION_PHASE_EXECUTED", target=f"phase-{phase}",
            details={"succeeded": succeeded, "failed": failed, "user": actor})
        return PhaseExecution(
            phase, title, False, True, succeeded, failed,
            sum(1 for s in stmts if s.status == "SKIPPED"), stmts,
            "Phase executed" if not failed else "Phase halted at first failure")

    # -- cleanup ------------------------------------------------------------

    def cleanup_candidates(self, mappings: Sequence[RoleMapping]) -> list[CleanupCandidate]:
        """Which legacy roles may be dropped. Read-only."""
        live = self._live_roles()
        hier = self._live_hierarchy()
        protected = self._protected()
        out: list[CleanupCandidate] = []
        for m in mappings:
            if not m.legacy_role:
                continue
            lg, t = m.legacy_role.upper(), m.target_role.upper()
            if lg in protected:
                out.append(CleanupCandidate(lg, t, False, "Protected system role"))
            elif lg not in live:
                out.append(CleanupCandidate(lg, t, False, "Legacy role no longer exists"))
            elif t not in live:
                out.append(CleanupCandidate(lg, t, False, "Target role has not been created"))
            elif lg not in hier.get(t, []):
                out.append(
                    CleanupCandidate(lg, t, False, "Legacy role is not yet linked under target")
                )
            else:
                out.append(CleanupCandidate(lg, t, True, "Migrated and linked"))
        return out

    def execute_cleanup(
        self, mappings: Sequence[RoleMapping], dry_run: bool = True,
        confirm: bool = False, actor: str = "SYSTEM",
    ) -> dict[str, Any]:
        """Preview (default) or DROP eligible legacy roles."""
        cands = self.cleanup_candidates(mappings)
        eligible = [c for c in cands if c.eligible]
        results: list[dict[str, Any]] = []
        if dry_run:
            for c in cands:
                results.append({"role": c.legacy_role,
                                "status": "PREVIEW" if c.eligible else "SKIPPED",
                                "detail": c.reason})
            return {"dry_run": True, "executed": False, "dropped": 0, "failed": 0,
                    "results": results,
                    "message": "Dry run - nothing was dropped."}
        if not confirm:
            raise ValidationError("Cleanup requires confirm=true; no changes were made")
        if not eligible:
            raise OperationFailedError("No eligible legacy roles to clean up")
        dropped = failed = 0
        for c in eligible:
            ok = False
            detail = "Dropped"
            try:
                validate_identifier(c.legacy_role)
                ok = bool(self.executor.delete_role(c.legacy_role))
            except (AppError, ValueError) as exc:
                detail = getattr(exc, "message", str(exc))
            if ok:
                dropped += 1
            else:
                failed += 1
                detail = detail if detail != "Dropped" else "Provider rejected DROP ROLE"
            results.append({"role": c.legacy_role,
                            "status": "SUCCEEDED" if ok else "FAILED", "detail": detail})
        self.audit_logger.log(
            action="MIGRATION_CLEANUP_EXECUTED", target="legacy-roles",
            details={"dropped": dropped, "failed": failed, "user": actor})
        return {"dry_run": False, "executed": True, "dropped": dropped, "failed": failed,
                "results": results, "message": "Cleanup executed"}

    # -- post-migration validation -----------------------------------------

    def validate(self, mappings: Sequence[RoleMapping]) -> list[ValidationCheck]:
        """Live checks against the provider. Read-only."""
        roles = self._live_roles()
        hier = self._live_hierarchy()
        protected = self._protected()
        if not roles:
            return [ValidationCheck(
                "CONNECTIVITY", False,
                "The provider returned no roles; validation cannot be trusted.")]
        checks: list[ValidationCheck] = []
        cycles = _find_cycles(hier)
        checks.append(
            ValidationCheck(
                "CYCLE_DETECTION",
                not cycles,
                "No cyclic inheritance" if not cycles else f"{len(cycles)} cycle(s) found",
                cycles[:50],
            )
        )
        custom = [r for r in roles if r not in protected]
        children = {c for cs in hier.values() for c in cs}
        orphans = [r for r in custom if r not in children and not hier.get(r)]
        checks.append(ValidationCheck(
            "ORPHAN_DETECTION", not orphans,
            "No orphan roles" if not orphans else f"{len(orphans)} orphan role(s)", orphans[:50]))
        bad = [r for r in custom if not _is_conforming(r)]
        checks.append(ValidationCheck(
            "NAMING_CONFLICT", not bad,
            "All custom roles follow the naming convention" if not bad
            else f"{len(bad)} role(s) do not follow the naming convention", bad[:50]))
        if mappings:
            missing = sorted({m.target_role.upper() for m in mappings} - roles)
            checks.append(
                ValidationCheck(
                    "TARGETS_EXIST",
                    not missing,
                    "All target roles exist"
                    if not missing
                    else f"{len(missing)} target role(s) missing",
                    missing[:50],
                )
            )
            absent = []
            for m in mappings:
                parent = self._resolve_parent(m, mappings)
                if parent and m.target_role.upper() not in hier.get(parent, []):
                    absent.append(f"{parent} -> {m.target_role.upper()}")
            checks.append(ValidationCheck(
                "PARENT_VALIDATION", not absent,
                "All planned hierarchy grants are present" if not absent
                else f"{len(absent)} planned grant(s) missing", absent[:50]))
            unlinked = [
                f"{m.target_role.upper()} -> {m.legacy_role.upper()}" for m in mappings
                if m.legacy_role and m.legacy_role.upper() in roles
                and m.legacy_role.upper() not in hier.get(m.target_role.upper(), [])]
            checks.append(ValidationCheck(
                "LEGACY_LINKED", not unlinked,
                "Surviving legacy roles are linked under their targets" if not unlinked
                else f"{len(unlinked)} legacy role(s) not linked", unlinked[:50]))
        return checks


# ---------------------------------------------------------------------------
# Sector blueprints (static catalogue)
# ---------------------------------------------------------------------------

SECTOR_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "fsi": {
        "label": "Financial Services (FSI)",
        "summary": "Strict PII handling, segregation of duties and SOC2-style role inheritance.",
        "roles": [
            ("FR_FSI_COMPLIANCE_OFFICER", None), ("FR_FSI_TRADER", None),
            ("FR_FSI_RISK_ANALYST", "FR_FSI_COMPLIANCE_OFFICER"),
            ("AR_FSI_PII_READ", "FR_FSI_COMPLIANCE_OFFICER"),
        ],
        "guardrails": [
            ("PII Access Logging", "Audit all PII schema access"),
            ("Dual-Authorisation", "Two admins for production grants"),
            ("Segregation of Duties", "Trader and compliance duties kept separate"),
        ],
    },
    "healthcare": {
        "label": "Healthcare & Life Sciences",
        "summary": "PHI minimisation with clinical/research separation.",
        "roles": [
            ("FR_HC_CLINICIAN", None), ("FR_HC_RESEARCHER", None),
            ("AR_HC_PHI_READ", "FR_HC_CLINICIAN"),
            ("AR_HC_DEIDENTIFIED_READ", "FR_HC_RESEARCHER"),
        ],
        "guardrails": [
            ("PHI Access Logging", "Audit every PHI access"),
            ("Automatic Revocation", "Sweep unused high-privilege roles"),
            ("Masking by Default", "Mask direct identifiers for non-clinical roles"),
        ],
    },
    "tech": {
        "label": "Technology & SaaS",
        "summary": "Engineering-led roles with service-account separation.",
        "roles": [
            ("FR_TECH_ENGINEER", None), ("FR_TECH_ANALYST", None),
            ("SR_TECH_PIPELINE", None), ("AR_TECH_RAW_READ", "FR_TECH_ENGINEER"),
        ],
        "guardrails": [
            ("Service Account Isolation", "Pipelines use SR_ roles only"),
            ("Automatic Revocation", "Sweep unused high-privilege roles"),
        ],
    },
    "retail": {
        "label": "Retail & E-commerce",
        "summary": "Customer data segmentation by region and function.",
        "roles": [
            ("FR_RETAIL_MERCHANDISER", None), ("FR_RETAIL_MARKETING", None),
            ("AR_RETAIL_CUSTOMER_READ", "FR_RETAIL_MARKETING"),
        ],
        "guardrails": [
            ("Geographic Fencing", "Restrict customer data by region"),
            ("Customer PII Masking", "Mask contact details outside marketing"),
        ],
    },
}
