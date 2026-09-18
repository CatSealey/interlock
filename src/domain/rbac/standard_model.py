"""Standard Database Role Model Definition

This is the canonical definition of the account-wide standardized database role model.
Used as the default template when initializing governance tables and as fallback in the service.

Based on: Documentation/Archive/Standardised RBAC via Database Roles/1a - Access Control Tables.sql
"""

# Standard access levels from the documented model
STANDARD_ACCESS_LEVELS = ['OWNER', 'WRITER', 'VIEW_WRITER', 'READER', 'METADATA']

STANDARD_DATABASE_ROLES = STANDARD_ACCESS_LEVELS
STANDARD_SCHEMA_ROLES = STANDARD_ACCESS_LEVELS

STANDARD_DATABASE_GRANTS = [
    ('WRITER', 'OWNER'),
    ('VIEW_WRITER', 'OWNER'),
    ('READER', 'WRITER'),
    ('READER', 'VIEW_WRITER'),
    ('METADATA', 'READER'),
]

STANDARD_SCHEMA_GRANTS = [
    ('WRITER', 'OWNER'),
    ('VIEW_WRITER', 'OWNER'),
    ('READER', 'WRITER'),
    ('READER', 'VIEW_WRITER'),
    ('METADATA', 'READER'),
]

STANDARD_PERMISSIONS = [
    # Database Layer
    ('DATABASE', 'OWNER', 'DIRECT', 'CREATE SCHEMA', None),
    ('DATABASE', 'OWNER', 'DIRECT', 'MODIFY', None),
    ('DATABASE', 'OWNER', 'DIRECT', 'MONITOR', None),
    ('DATABASE', 'WRITER', 'DIRECT', 'USAGE', None),
    ('DATABASE', 'VIEW_WRITER', 'DIRECT', 'USAGE', None),
    ('DATABASE', 'READER', 'DIRECT', 'USAGE', None),
    ('DATABASE', 'METADATA', 'DIRECT', 'USAGE', None),

    # Schema Layer
    ('SCHEMA', 'OWNER', 'DIRECT', 'OWNERSHIP', None),
    ('SCHEMA', 'OWNER', 'CHILD', 'OWNERSHIP', 'TABLE'),
    ('SCHEMA', 'OWNER', 'CHILD', 'OWNERSHIP', 'SEQUENCE'),
    ('SCHEMA', 'OWNER', 'CHILD', 'OWNERSHIP', 'FILE FORMAT'),

    ('SCHEMA', 'WRITER', 'CHILD', 'INSERT', 'TABLE'),
    ('SCHEMA', 'WRITER', 'CHILD', 'UPDATE', 'TABLE'),
    ('SCHEMA', 'WRITER', 'CHILD', 'TRUNCATE', 'TABLE'),
    ('SCHEMA', 'WRITER', 'CHILD', 'DELETE', 'TABLE'),
    ('SCHEMA', 'WRITER', 'CHILD', 'USAGE', 'PROCEDURE'),
    ('SCHEMA', 'WRITER', 'CHILD', 'USAGE', 'STAGE'),
    ('SCHEMA', 'WRITER', 'CHILD', 'USAGE', 'FILE FORMAT'),

    ('SCHEMA', 'VIEW_WRITER', 'DIRECT', 'CREATE VIEW', None),

    ('SCHEMA', 'READER', 'CHILD', 'SELECT', 'TABLE'),
    ('SCHEMA', 'READER', 'CHILD', 'SELECT', 'VIEW'),
    ('SCHEMA', 'READER', 'CHILD', 'SELECT', 'MATERIALIZED VIEW'),
    ('SCHEMA', 'READER', 'CHILD', 'USAGE', 'SEQUENCE'),
    ('SCHEMA', 'READER', 'CHILD', 'USAGE', 'FUNCTION'),

    ('SCHEMA', 'METADATA', 'DIRECT', 'USAGE', None),
    ('SCHEMA', 'METADATA', 'DIRECT', 'MONITOR', None),
    ('SCHEMA', 'METADATA', 'CHILD', 'REFERENCES', 'TABLE'),
    ('SCHEMA', 'METADATA', 'CHILD', 'REFERENCES', 'VIEW')
]


def get_standard_model() -> dict:
    """Return get standard model."""
    return {
        'database_roles': STANDARD_DATABASE_ROLES,
        'schema_roles': STANDARD_SCHEMA_ROLES,
        'database_grants': STANDARD_DATABASE_GRANTS,
        'schema_grants': STANDARD_SCHEMA_GRANTS,
        'permissions': STANDARD_PERMISSIONS
    }


def seed_standard_roles_config() -> list:
    """Generate role configuration records for seeding"""
    roles = []
    for role_level in STANDARD_DATABASE_ROLES:
        roles.append({
            'ROLE_ID': f'DB_{role_level}',
            'LAYER': 'DATABASE',
            'ROLE_LEVEL': role_level,
            'DESCRIPTION': (
                f'Database {role_level.lower()} with '
                f'{get_role_description(role_level, "DATABASE")}'
            ),
        })

    for role_level in STANDARD_SCHEMA_ROLES:
        roles.append({
            'ROLE_ID': f'SCH_{role_level}',
            'LAYER': 'SCHEMA',
            'ROLE_LEVEL': role_level,
            'DESCRIPTION': (
                f'Schema {role_level.lower()} with '
                f'{get_role_description(role_level, "SCHEMA")}'
            ),
        })

    return roles


def seed_standard_grants_config() -> list:
    """Generate grant configuration records for seeding"""
    grants = []

    for idx, (child, parent) in enumerate(STANDARD_DATABASE_GRANTS, 1):
        grants.append({
            'GRANT_ID': f'GRANT_DB_{idx}',
            'LAYER': 'DATABASE',
            'CHILD_LEVEL': child,
            'PARENT_LEVEL': parent,
            'DESCRIPTION': f'{child} inherits from {parent}',
        })

    for idx, (child, parent) in enumerate(STANDARD_SCHEMA_GRANTS, 1):
        grants.append({
            'GRANT_ID': f'GRANT_SCH_{idx}',
            'LAYER': 'SCHEMA',
            'CHILD_LEVEL': child,
            'PARENT_LEVEL': parent,
            'DESCRIPTION': f'{child} inherits from {parent}',
        })

    return grants


def seed_standard_permissions_config() -> list:
    """Generate permission records for seeding"""
    permissions = []

    # Map the canonical permissions to specific Role IDs
    for layer, level, p_type, privilege, obj in STANDARD_PERMISSIONS:
        # Determine Role ID Based on Layer and Level
        prefix = 'DB_' if layer == 'DATABASE' else 'SCH_'
        role_id = f"{prefix}{level}"

        permissions.append({
            'ROLE_ID': role_id,
            'PRIVILEGE': privilege,
            'CHILD_OBJECT_TYPE': obj,
            'PRIVILEGE_TYPE': p_type
        })

    return permissions


def get_role_description(role_level: str, layer: str) -> str:
    """Get a friendly description for a role"""
    descriptions = {
        ('OWNER', 'DATABASE'): 'full control over database',
        ('OWNER', 'SCHEMA'): 'full control over schema',
        ('WRITER', 'DATABASE'): 'create schema permission',
        ('WRITER', 'SCHEMA'): 'DML permission (INSERT/UPDATE/DELETE)',
        ('VIEW_WRITER', 'DATABASE'): 'create materialized views',
        ('VIEW_WRITER', 'SCHEMA'): 'create materialized views in schema',
        ('READER', 'DATABASE'): 'query permission',
        ('READER', 'SCHEMA'): 'SELECT permission on tables and views',
        ('METADATA', 'DATABASE'): 'metadata viewer',
        ('METADATA', 'SCHEMA'): 'metadata viewer',
    }
    return descriptions.get((role_level, layer), 'standard permission level')


def seed_standard_role_permissions() -> list:
    """Generate role permission mappings from standard privilege definitions

    Creates the junction between standardized roles and their assigned privileges.
    Each role gets the privileges defined for its access level in the privilege matrix.
    """
    permissions = []
    permission_id_counter = 1

    # Standard privilege matrix: maps (LAYER, ACCESS_LEVEL) -> list of (
    # PRIVILEGE_TYPE, PRIVILEGE, CHILD_OBJECT_TYPE)
    standard_privileges = {
        ('DATABASE', 'OWNER'): [
            ('DIRECT', 'CREATE SCHEMA', None),
        ],
        ('DATABASE', 'WRITER'): [
            ('DIRECT', 'USAGE', None),
        ],
        ('DATABASE', 'VIEW_WRITER'): [
            ('DIRECT', 'USAGE', None),
        ],
        ('DATABASE', 'READER'): [
            ('DIRECT', 'USAGE', None),
        ],
        ('DATABASE', 'METADATA'): [
            ('DIRECT', 'USAGE', None),
        ],
        ('SCHEMA', 'OWNER'): [
            ('DIRECT', 'OWNERSHIP', None),
            ('CHILD', 'OWNERSHIP', 'TABLE'),
            ('CHILD', 'OWNERSHIP', 'SEQUENCE'),
            ('CHILD', 'OWNERSHIP', 'FILE FORMAT'),
        ],
        ('SCHEMA', 'WRITER'): [
            ('CHILD', 'INSERT', 'TABLE'),
            ('CHILD', 'UPDATE', 'TABLE'),
            ('CHILD', 'TRUNCATE', 'TABLE'),
            ('CHILD', 'DELETE', 'TABLE'),
            ('CHILD', 'INSERT', 'ICEBERG TABLE'),
            ('CHILD', 'UPDATE', 'ICEBERG TABLE'),
            ('CHILD', 'TRUNCATE', 'ICEBERG TABLE'),
            ('CHILD', 'DELETE', 'ICEBERG TABLE'),
            ('CHILD', 'OPERATE', 'DYNAMIC TABLE'),
            ('CHILD', 'USAGE', 'PROCEDURE'),
            ('CHILD', 'USAGE', 'STAGE'),
            ('CHILD', 'USAGE', 'FILE FORMAT'),
        ],
        ('SCHEMA', 'VIEW_WRITER'): [
            ('DIRECT', 'CREATE VIEW', None),
        ],
        ('SCHEMA', 'READER'): [
            ('CHILD', 'SELECT', 'TABLE'),
            ('CHILD', 'SELECT', 'VIEW'),
            ('CHILD', 'SELECT', 'MATERIALIZED VIEW'),
            ('CHILD', 'SELECT', 'ICEBERG TABLE'),
            ('CHILD', 'SELECT', 'EXTERNAL TABLE'),
            ('CHILD', 'SELECT', 'DYNAMIC TABLE'),
            ('CHILD', 'USAGE', 'SEQUENCE'),
            ('CHILD', 'USAGE', 'FUNCTION'),
        ],
        ('SCHEMA', 'METADATA'): [
            ('DIRECT', 'USAGE', None),
            ('DIRECT', 'MONITOR', None),
            ('CHILD', 'REFERENCES', 'TABLE'),
            ('CHILD', 'REFERENCES', 'VIEW'),
            ('CHILD', 'REFERENCES', 'MATERIALIZED VIEW'),
            ('CHILD', 'REFERENCES', 'ICEBERG TABLE'),
            ('CHILD', 'REFERENCES', 'EXTERNAL TABLE'),
            ('CHILD', 'MONITOR', 'DYNAMIC TABLE'),
        ],
    }

    # Generate permissions for each standardized role
    for role_level in STANDARD_DATABASE_ROLES:
        role_id = f'DB_{role_level}'
        for priv_type, privilege, child_obj_type in standard_privileges.get(
            ('DATABASE', role_level), []):
            perm_id = f'ROLEPERM_{permission_id_counter:05d}'
            permission_id_counter += 1
            permissions.append({
                'ROLE_PERMISSION_ID': perm_id,
                'ROLE_ID': role_id,
                'PRIVILEGE': privilege,
                'PRIVILEGE_TYPE': priv_type,
                'CHILD_OBJECT_TYPE': child_obj_type,
            })

    for role_level in STANDARD_SCHEMA_ROLES:
        role_id = f'SCH_{role_level}'
        for priv_type, privilege, child_obj_type in standard_privileges.get(
            ('SCHEMA', role_level), []):
            perm_id = f'ROLEPERM_{permission_id_counter:05d}'
            permission_id_counter += 1
            permissions.append({
                'ROLE_PERMISSION_ID': perm_id,
                'ROLE_ID': role_id,
                'PRIVILEGE': privilege,
                'PRIVILEGE_TYPE': priv_type,
                'CHILD_OBJECT_TYPE': child_obj_type,
            })

    return permissions
