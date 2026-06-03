import unittest

from utils.governance_repository import DictStateStore, GovernanceRepository


class GovernanceRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = GovernanceRepository.with_state_store(DictStateStore())

    def test_save_replaces_existing_record_by_key(self) -> None:
        self.repository.save(
            'RBAC_ROLE_DEFINITIONS',
            {
                'ROLE_NAME': 'GSTT__ENGINEER',
                'TRUST_CODE': 'GSTT',
                'ROLE_SCOPE': 'ACCOUNT',
                'ACCESS_LEVEL': None,
                'ROLE_TYPE': 'ENGINEER',
                'DATABASE_NAME': None,
                'SCHEMA_NAME': None,
                'PARENT_ROLE_NAME': None,
                'IS_BESPOKE': False,
                'IS_ENABLED': True,
                'SOURCE_MODEL': 'GOVSPHERE',
                'NOTES': 'first',
            },
        )
        self.repository.save(
            'RBAC_ROLE_DEFINITIONS',
            {
                'ROLE_NAME': 'GSTT__ENGINEER',
                'TRUST_CODE': 'GSTT',
                'ROLE_SCOPE': 'ACCOUNT',
                'ACCESS_LEVEL': None,
                'ROLE_TYPE': 'ENGINEER',
                'DATABASE_NAME': None,
                'SCHEMA_NAME': None,
                'PARENT_ROLE_NAME': None,
                'IS_BESPOKE': False,
                'IS_ENABLED': True,
                'SOURCE_MODEL': 'GOVSPHERE',
                'NOTES': 'updated',
            },
        )

        records = self.repository.load_all('RBAC_ROLE_DEFINITIONS')
        self.assertEqual(1, len(records))
        self.assertEqual('updated', records[0]['NOTES'])

    def test_count_supports_predicate(self) -> None:
        self.repository.save(
            'RLS_POLICY_DEFINITIONS',
            {
                'POLICY_NAME': 'RAP_A',
                'TARGET_DATABASE': 'DB',
                'TARGET_SCHEMA': 'SCHEMA',
                'TARGET_TABLE': 'TABLE_A',
                'FILTER_COLUMN': 'REGION',
                'ENTITLED_ROLE_NAME': None,
                'FILTER_EXPRESSION': 'REGION = 1',
                'IS_ACTIVE': True,
            },
        )
        self.repository.save(
            'RLS_POLICY_DEFINITIONS',
            {
                'POLICY_NAME': 'RAP_B',
                'TARGET_DATABASE': 'DB',
                'TARGET_SCHEMA': 'SCHEMA',
                'TARGET_TABLE': 'TABLE_B',
                'FILTER_COLUMN': 'REGION',
                'ENTITLED_ROLE_NAME': None,
                'FILTER_EXPRESSION': 'REGION = 2',
                'IS_ACTIVE': False,
            },
        )

        count = self.repository.count('RLS_POLICY_DEFINITIONS', lambda record: bool(record.get('IS_ACTIVE')))
        self.assertEqual(1, count)


if __name__ == '__main__':
    unittest.main()
