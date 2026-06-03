import unittest
from pathlib import Path

from utils.governance_models import RlsPolicy, RoleBinding, RoleDefinition, SodRule
from utils.governance_repository import DictStateStore, GovernanceRepository
from utils.governance_service import build_governance_services


class GovernanceHealthServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        repository = GovernanceRepository.with_state_store(DictStateStore())
        docs_root = Path('/Users/csealey/Git/snowflake-security-streamlit/Documentation')
        self.services = build_governance_services(repository, docs_root)

    def test_health_scan_flags_multiple_metadata_issues(self) -> None:
        self.services.rbac.save_role_definition(
            RoleDefinition(
                role_name='GSTT__BESPOKE',
                trust_code='GSTT',
                role_scope='ACCOUNT',
                access_level=None,
                role_type='BESPOKE',
                database_name=None,
                schema_name=None,
                parent_role_name=None,
                is_bespoke=True,
                is_enabled=True,
                source_model='GOVSPHERE',
                notes=None,
            )
        )
        self.services.rbac.save_role_binding(
            RoleBinding(
                role_name='MISSING__ROLE',
                grantee_type='ROLE',
                grantee_name='GSTT__ENGINEER',
                binding_reason=None,
                is_exception=False,
                approved_by=None,
            )
        )
        self.services.rls.save_policy(
            RlsPolicy(
                policy_name='RAP_EMPTY',
                target_database='DB',
                target_schema='SCHEMA',
                target_table='TABLE',
                filter_column='REGION',
                entitled_role_name='UNKNOWN__ROLE',
                filter_expression=None,
                is_active=True,
            )
        )
        self.services.sod.save_rule(
            SodRule(
                rule_id='SOD_001',
                rule_name='Invalid rule',
                role_name_a='GSTT__BESPOKE',
                role_name_b='GSTT__BESPOKE',
                risk_level='HIGH',
                exception_allowed=False,
                description=None,
            )
        )

        findings = self.services.health.run_scan()
        finding_details = {finding.details for finding in findings}

        self.assertIn('Bespoke roles should include operator notes.', finding_details)
        self.assertIn('Binding references a role that is not defined.', finding_details)
        self.assertIn('Policy is missing a filter expression.', finding_details)
        self.assertIn('Policy references an undefined entitled role.', finding_details)
        self.assertIn('SoD rules must compare two different roles.', finding_details)
        self.assertEqual(len(findings), len(self.services.health.list_findings()))


if __name__ == '__main__':
    unittest.main()
