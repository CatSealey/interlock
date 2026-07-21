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


def get_standard_model() -> dict:
    """Return the standard RBAC model definition"""
    return {
        'database_roles': STANDARD_DATABASE_ROLES,
        'schema_roles': STANDARD_SCHEMA_ROLES,
        'database_grants': STANDARD_DATABASE_GRANTS,
        'schema_grants': STANDARD_SCHEMA_GRANTS,
    }


def seed_standard_roles_config() -> list:
    """Generate role configuration records for seeding"""
    roles = []
    for role_level in STANDARD_DATABASE_ROLES:
        roles.append({
            'ROLE_ID': f'DB_{role_level}',
            'LAYER': 'DATABASE',
            'ROLE_LEVEL': role_level,
            'DESCRIPTION': f'Database {role_level.lower()} with {get_role_description(role_level, "DATABASE")}',
        })

    for role_level in STANDARD_SCHEMA_ROLES:
        roles.append({
            'ROLE_ID': f'SCH_{role_level}',
            'LAYER': 'SCHEMA',
            'ROLE_LEVEL': role_level,
            'DESCRIPTION': f'Schema {role_level.lower()} with {get_role_description(role_level, "SCHEMA")}',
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
