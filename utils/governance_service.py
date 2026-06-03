from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from uuid import uuid4

from config import DRIFT_STATUSES
from utils.governance_models import (
    AuditEvent,
    DocumentationEntry,
    DriftFinding,
    LegacyRoleCandidate,
    RlsPolicy,
    RoleBinding,
    RoleDefinition,
    SodException,
    SodRule,
)
from utils.governance_repository import GovernanceRepository


class GovernanceNamingService:
    def build_role_name(
        self,
        trust_code: str,
        role_type: str,
        access_level: str,
        role_scope: str,
        database_name: str,
        schema_name: str,
    ) -> str:
        normalized_scope = role_scope.upper()
        if normalized_scope == 'ACCOUNT':
            return f"{trust_code.strip().upper()}__{role_type.strip().upper()}"
        if normalized_scope == 'DATABASE':
            return '__'.join(part for part in (database_name.strip().upper(), 'DB', access_level.strip().upper()) if part)
        return '__'.join(
            part for part in (database_name.strip().upper(), schema_name.strip().upper(), 'SC', access_level.strip().upper()) if part
        )

    def build_role_preview(self, role_name: str, role_scope: str) -> str:
        if role_scope.upper() == 'ACCOUNT':
            return f"CREATE ROLE IF NOT EXISTS {role_name};"
        return f"CREATE DATABASE ROLE IF NOT EXISTS {role_name};"

    def build_binding_preview(self, role_name: str, grantee_name: str, grantee_type: str) -> str:
        if grantee_type.upper() == 'USER':
            return f"GRANT ROLE {role_name} TO USER {grantee_name};"
        return f"GRANT ROLE {role_name} TO ROLE {grantee_name};"

    def build_row_access_preview(self, policy: RlsPolicy) -> str:
        expression = policy.filter_expression or '<expression>'
        return (
            f"CREATE ROW ACCESS POLICY {policy.policy_name} AS ({policy.filter_column} VARCHAR) "
            f"RETURNS BOOLEAN -> {expression};"
        )


class GovernanceAuditService:
    def __init__(self, repository: GovernanceRepository) -> None:
        self.repository = repository

    def record(self, action_type: str, target_object: str, details: str, execution_status: str = 'SUCCESS') -> None:
        event = AuditEvent(
            event_at=str(date.today()),
            actor='APP_USER',
            action_type=action_type,
            target_object=target_object,
            execution_status=execution_status,
            details=details,
        )
        self.repository.save('GOVERNANCE_AUDIT_LOG', event.to_record())

    def recent(self, limit: int = 10) -> list[AuditEvent]:
        records = list(reversed(self.repository.load_all('GOVERNANCE_AUDIT_LOG')))
        return [AuditEvent.from_record(record) for record in records[:limit]]


class GovernanceMetricsService:
    def __init__(self, repository: GovernanceRepository) -> None:
        self.repository = repository

    def overview(self) -> dict[str, int]:
        return {
            'managed_roles': self.repository.count('RBAC_ROLE_DEFINITIONS'),
            'role_bindings': self.repository.count('RBAC_ROLE_BINDINGS'),
            'active_rls_policies': self.repository.count('RLS_POLICY_DEFINITIONS', lambda record: bool(record.get('IS_ACTIVE'))),
            'open_drift_findings': self.repository.count('DRIFT_FINDINGS', lambda record: record.get('STATUS') == 'OPEN'),
        }


class GovernanceRbacService:
    def __init__(self, repository: GovernanceRepository, audit: GovernanceAuditService) -> None:
        self.repository = repository
        self.audit = audit

    def list_role_definitions(self) -> list[RoleDefinition]:
        return [RoleDefinition.from_record(record) for record in self.repository.load_all('RBAC_ROLE_DEFINITIONS')]

    def save_role_definition(self, role: RoleDefinition) -> None:
        self.repository.save('RBAC_ROLE_DEFINITIONS', role.to_record())
        self.audit.record('RBAC_ROLE_SAVE', role.role_name, 'Saved managed role definition.')

    def list_role_bindings(self) -> list[RoleBinding]:
        return [RoleBinding.from_record(record) for record in self.repository.load_all('RBAC_ROLE_BINDINGS')]

    def save_role_binding(self, binding: RoleBinding) -> None:
        self.repository.save('RBAC_ROLE_BINDINGS', binding.to_record())
        self.audit.record('RBAC_BINDING_SAVE', f'{binding.role_name}->{binding.grantee_name}', 'Saved role binding.')


class GovernanceRlsService:
    def __init__(self, repository: GovernanceRepository, audit: GovernanceAuditService) -> None:
        self.repository = repository
        self.audit = audit

    def list_policies(self) -> list[RlsPolicy]:
        return [RlsPolicy.from_record(record) for record in self.repository.load_all('RLS_POLICY_DEFINITIONS')]

    def save_policy(self, policy: RlsPolicy) -> None:
        self.repository.save('RLS_POLICY_DEFINITIONS', policy.to_record())
        self.audit.record('RLS_POLICY_SAVE', policy.policy_name, 'Saved row-level security policy draft.')


class GovernanceSodService:
    def __init__(self, repository: GovernanceRepository, audit: GovernanceAuditService) -> None:
        self.repository = repository
        self.audit = audit

    def list_rules(self) -> list[SodRule]:
        return [SodRule.from_record(record) for record in self.repository.load_all('SOD_RULES')]

    def save_rule(self, rule: SodRule) -> None:
        self.repository.save('SOD_RULES', rule.to_record())
        self.audit.record('SOD_RULE_SAVE', rule.rule_id, 'Saved SoD conflict rule.')

    def list_exceptions(self) -> list[SodException]:
        return [SodException.from_record(record) for record in self.repository.load_all('SOD_EXCEPTIONS')]

    def save_exception(self, exception: SodException) -> None:
        self.repository.save('SOD_EXCEPTIONS', exception.to_record())
        self.audit.record('SOD_EXCEPTION_SAVE', exception.user_name, 'Saved SoD exception.')

    def default_exception_expiry(self) -> date:
        return date.today() + timedelta(days=7)


class GovernanceHealthService:
    def __init__(
        self,
        repository: GovernanceRepository,
        rbac: GovernanceRbacService,
        rls: GovernanceRlsService,
        sod: GovernanceSodService,
        audit: GovernanceAuditService,
    ) -> None:
        self.repository = repository
        self.rbac = rbac
        self.rls = rls
        self.sod = sod
        self.audit = audit

    def list_findings(self) -> list[DriftFinding]:
        return [DriftFinding.from_record(record) for record in self.repository.load_all('DRIFT_FINDINGS')]

    def run_scan(self) -> list[DriftFinding]:
        roles = self.rbac.list_role_definitions()
        bindings = self.rbac.list_role_bindings()
        policies = self.rls.list_policies()
        sod_rules = self.sod.list_rules()
        role_names = {role.role_name for role in roles}
        findings: list[DriftFinding] = []

        for role in roles:
            if role.role_type == 'BESPOKE' and not (role.notes or '').strip():
                findings.append(self._finding(f'RBAC:{role.role_name}', 'Bespoke roles should include operator notes.'))
            if role.role_scope == 'SCHEMA' and not role.schema_name:
                findings.append(self._finding(f'RBAC:{role.role_name}', 'Schema-scoped roles require a schema name.'))
            if role.role_scope in {'DATABASE', 'SCHEMA'} and not role.database_name:
                findings.append(self._finding(f'RBAC:{role.role_name}', 'Data-scoped roles require a database name.'))

        for binding in bindings:
            if binding.role_name not in role_names:
                findings.append(self._finding(f'BINDING:{binding.role_name}', 'Binding references a role that is not defined.'))

        for policy in policies:
            if not (policy.filter_expression or '').strip():
                findings.append(self._finding(f'RLS:{policy.policy_name}', 'Policy is missing a filter expression.'))
            if policy.entitled_role_name and policy.entitled_role_name not in role_names:
                findings.append(self._finding(f'RLS:{policy.policy_name}', 'Policy references an undefined entitled role.'))

        for rule in sod_rules:
            if rule.role_name_a == rule.role_name_b:
                findings.append(self._finding(f'SOD:{rule.rule_id}', 'SoD rules must compare two different roles.'))

        self.repository.replace_all('DRIFT_FINDINGS', [finding.to_record() for finding in findings])
        self.audit.record('HEALTH_SCAN', 'DRIFT_FINDINGS', f'Generated {len(findings)} automated findings.')
        return findings

    def _finding(self, target_object: str, details: str) -> DriftFinding:
        return DriftFinding(
            finding_id=str(uuid4()),
            finding_type='AUTO_SCAN',
            target_object=target_object,
            status=DRIFT_STATUSES[0],
            details=details,
            detected_at=str(date.today()),
        )


class GovernanceMigrationService:
    def __init__(self, rbac: GovernanceRbacService, audit: GovernanceAuditService) -> None:
        self.rbac = rbac
        self.audit = audit

    def parse_legacy_roles(self, role_names: list[str]) -> list[LegacyRoleCandidate]:
        output: list[LegacyRoleCandidate] = []
        for role_name in role_names:
            candidate = self._parse_legacy_role_name(role_name)
            if candidate is not None:
                output.append(candidate)
        return output

    def import_account_role_candidates(self, candidates: list[LegacyRoleCandidate]) -> list[RoleDefinition]:
        imported: list[RoleDefinition] = []
        for candidate in candidates:
            if candidate.suggested_scope != 'ACCOUNT' or not candidate.suggested_role_type:
                continue
            role = RoleDefinition(
                role_name=candidate.raw_role_name,
                trust_code=candidate.trust_code,
                role_scope='ACCOUNT',
                access_level=None,
                role_type=candidate.suggested_role_type,
                database_name=None,
                schema_name=None,
                parent_role_name=None,
                is_bespoke=candidate.suggested_role_type == 'BESPOKE',
                is_enabled=True,
                source_model='LEGACY_IMPORT',
                notes='Imported from archived naming convention preview.',
            )
            self.rbac.save_role_definition(role)
            imported.append(role)
        if imported:
            self.audit.record('LEGACY_IMPORT', 'RBAC_ROLE_DEFINITIONS', f'Imported {len(imported)} legacy account-role drafts.')
        return imported

    def _parse_legacy_role_name(self, role_name: str) -> LegacyRoleCandidate | None:
        cleaned = role_name.strip().upper()
        if not cleaned:
            return None
        parts = cleaned.split('__')
        if len(parts) == 2:
            return LegacyRoleCandidate(
                raw_role_name=cleaned,
                pattern='TRUST_ACCOUNT_ROLE',
                suggested_scope='ACCOUNT',
                trust_code=parts[0],
                suggested_role_type=parts[1],
            )
        if len(parts) >= 3 and parts[-2] == 'DB':
            return LegacyRoleCandidate(
                raw_role_name=cleaned,
                pattern='DATABASE_ROLE',
                suggested_scope='DATABASE',
                database_name='__'.join(parts[:-2]),
                access_level=parts[-1],
            )
        if len(parts) >= 4 and parts[-2] == 'SC':
            return LegacyRoleCandidate(
                raw_role_name=cleaned,
                pattern='SCHEMA_ROLE',
                suggested_scope='SCHEMA',
                database_name='__'.join(parts[:-3]),
                schema_name=parts[-3],
                access_level=parts[-1],
            )
        return LegacyRoleCandidate(raw_role_name=cleaned, pattern='UNCLASSIFIED', suggested_scope='ACCOUNT')


class GovernanceDocumentationService:
    def __init__(self, docs_root: Path) -> None:
        self.docs_root = docs_root

    def list_documents(self) -> list[DocumentationEntry]:
        entries: list[DocumentationEntry] = []
        for path in sorted(self.docs_root.glob('*.md')):
            entries.append(DocumentationEntry(name=path.name, path=str(path), content=path.read_text()))
        return entries


@dataclass(frozen=True)
class GovernanceServiceBundle:
    naming: GovernanceNamingService
    audit: GovernanceAuditService
    metrics: GovernanceMetricsService
    rbac: GovernanceRbacService
    rls: GovernanceRlsService
    sod: GovernanceSodService
    health: GovernanceHealthService
    migration: GovernanceMigrationService
    documentation: GovernanceDocumentationService


def build_governance_services(repository: GovernanceRepository, docs_root: Path) -> GovernanceServiceBundle:
    naming = GovernanceNamingService()
    audit = GovernanceAuditService(repository)
    metrics = GovernanceMetricsService(repository)
    rbac = GovernanceRbacService(repository, audit)
    rls = GovernanceRlsService(repository, audit)
    sod = GovernanceSodService(repository, audit)
    health = GovernanceHealthService(repository, rbac, rls, sod, audit)
    migration = GovernanceMigrationService(rbac, audit)
    documentation = GovernanceDocumentationService(docs_root)
    return GovernanceServiceBundle(
        naming=naming,
        audit=audit,
        metrics=metrics,
        rbac=rbac,
        rls=rls,
        sod=sod,
        health=health,
        migration=migration,
        documentation=documentation,
    )
