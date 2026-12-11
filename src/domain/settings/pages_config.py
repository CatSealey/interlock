"""Static page and tab configuration for feature-visibility settings.

This is the single source of truth for which pages and tabs exist. It
replaces the former AST scan of ``pages/*.py`` (``PAGE_METADATA``), so the
settings service, the setup service and the API no longer depend on the
legacy Streamlit ``pages/`` directory.

Keys are stable page ids used in persisted settings; ``label`` and ``tabs``
are display names.
"""

from __future__ import annotations

import copy
from typing import Any, Dict

PAGES_CONFIG: Dict[str, Dict[str, Any]] = {'0_Home': {'label': 'Home', 'tabs': []},
 '1_RBAC_Orchestration': {'label': 'RBAC Orchestration',
                          'tabs': ['Account Roles',
                                   'Quick Start Templates',
                                   'Database Roles',
                                   'Role Management',
                                   'Reconciliation & Drift',
                                   'Auto-Revoke & Guardrails']},
 '2_FGAC_Planner': {'label': 'FGAC Planner',
                    'tabs': ['Row Access Policies (RLS)',
                             'Column-Level Security (CLS)',
                             'Tag-Based DDM',
                             'Policy Review',
                             'Coverage Dashboard']},
 '3_SoD_Workspace': {'label': 'SoD Workspace',
                     'tabs': ['Conflict Matrix',
                              'Violation Scanner',
                              'Break-Glass Exceptions',
                              'Exception Audit']},
 '4_Health_Checks': {'label': 'Health Checks',
                     'tabs': ['Dormancy Sweeper',
                              'Privilege Footprint',
                              'Future Grants',
                              'Network Perimeter',
                              'Resource Auditor',
                              'Health Dashboard']},
 '5_User_Management': {'label': 'User Management',
                       'tabs': ['User Provisioning',
                                'Role & SoD Assignment',
                                'User Offboarding',
                                'Credentials & Tokens',
                                'Partner & Contractor Access',
                                'Service Accounts']},
 '6_Auth_Network_Security': {'label': 'Auth & Network Security',
                             'tabs': ['Network Explorer',
                                      'Authentication',
                                      'Auth Policies',
                                      'Network Policies',
                                      'Service Principals',
                                      'Sessions',
                                      'Compliance',
                                      'Audit']},
 '7_Monitoring': {'label': 'Monitoring & Observability',
                  'tabs': ['RBAC Drift',
                           'Task Monitoring',
                           'Alert Monitoring',
                           'Data Ingestion',
                           'Trust Center',
                           'Access History',
                           'Login History',
                           'Notifications',
                           'Configuration',
                           'Dashboard']},
 '8_Integrations': {'label': 'Integrations',
                    'tabs': ['Notifications',
                             'Data Tools',
                             'Identity Providers',
                             'Custom Webhooks',
                             'Credentials',
                             'Keys & Certificates',
                             'Network Rules',
                             'Testing',
                             'Configuration',
                             'Audit Log']},
 '9_Data_Governance': {'label': 'Data Governance',
                       'tabs': ['Asset Catalog',
                                'Data Lineage',
                                'Quality Metrics',
                                'Sensitivity Labels']},
 '10_Migration_Studio': {'label': 'Migration Studio',
                         'tabs': ['Assessment',
                                  'Import & Normalize',
                                  'Plan & Dry Run',
                                  'Staged Execution',
                                  'Cleanup',
                                  'Sector-Specific',
                                  'Post-Migration']},
 '11_Governance_Templates': {'label': 'Governance Templates',
                             'tabs': ['Template Library',
                                      'Sector Guidance',
                                      'Access Review',
                                      'Role Register',
                                      'Change Requests',
                                      'Bespoke Approvals',
                                      'Compliance Docs',
                                      'Best Practices',
                                      'Training',
                                      'Audit Trail']},
 '12_Knowledge_Base': {'label': 'Knowledge Base',
                       'tabs': ['Browse Documentation', 'Search', 'Information']},
 '13_Settings': {'label': 'Settings', 'tabs': []}}


def get_pages_config() -> Dict[str, Dict[str, Any]]:
    """Return a copy of the page/tab configuration (callers may mutate it)."""
    return copy.deepcopy(PAGES_CONFIG)
