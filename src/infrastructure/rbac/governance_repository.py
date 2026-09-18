"""Governance Repository - Persistence for Database Role Governance"""

import logging
import uuid
from typing import List, Optional, Dict
from src.domain.rbac.contracts import GovernanceRepository
from src.domain.rbac.governance_models import (
    GovAccessPrivilege,
    GovAccessHierarchyNode,
    GovManagedDatabase,
    GovLayer,
    GovPrivilegeType
)
from src.infrastructure.persistence.control_schema import ControlSchema
from src.infrastructure.sql_dialect_factory import SqlDialectFactory
from src.infrastructure.databases.errors import DRIVER_ERRORS
from src.domain.rbac.standard_model import (
    STANDARD_PERMISSIONS,
    seed_standard_grants_config,
    seed_standard_permissions_config,
    seed_standard_roles_config,
)

logger = logging.getLogger(__name__)

# Default governance model, seeded only when the tables are empty.
DEFAULT_ACCESS_HIERARCHY = (
    ('DATABASE', 'OWNER', 'PLATFORM', None),
    ('DATABASE', 'WRITER', 'DATABASE', 'OWNER'),
    ('DATABASE', 'VIEW_WRITER', 'DATABASE', 'OWNER'),
    ('DATABASE', 'READER', 'DATABASE', 'WRITER'),
    ('DATABASE', 'READER', 'DATABASE', 'VIEW_WRITER'),
    ('DATABASE', 'METADATA', 'DATABASE', 'READER'),
    ('SCHEMA', 'OWNER', 'DATABASE', 'OWNER'),
    ('SCHEMA', 'WRITER', 'DATABASE', 'WRITER'),
    ('SCHEMA', 'WRITER', 'SCHEMA', 'OWNER'),
    ('SCHEMA', 'VIEW_WRITER', 'DATABASE', 'VIEW_WRITER'),
    ('SCHEMA', 'VIEW_WRITER', 'SCHEMA', 'OWNER'),
    ('SCHEMA', 'READER', 'DATABASE', 'READER'),
    ('SCHEMA', 'READER', 'SCHEMA', 'WRITER'),
    ('SCHEMA', 'READER', 'SCHEMA', 'VIEW_WRITER'),
    ('SCHEMA', 'METADATA', 'DATABASE', 'METADATA'),
    ('SCHEMA', 'METADATA', 'SCHEMA', 'READER'),
)

DEFAULT_SOD_RULES = (
    ('SYSADMIN', 'SECURITYADMIN', 'CRITICAL',
     'Cannot hold both System Admin and Security Admin roles'),
    ('ACCOUNTADMIN', 'SECURITYADMIN', 'CRITICAL',
     'Account Admin and Security Admin should be separate'),
    ('DB_OWNER', 'SEC_AUDIT', 'HIGH', 'Database Owner cannot also be the Security Auditor'),
    ('DATA_ENG', 'DATA_ANALYST', 'MEDIUM',
     'Data Engineer and Data Analyst separation for production data'),
)

class GovernanceRepositoryImpl(GovernanceRepository):
    """
    Operates on the configured control schema.

    Contains no provider SQL: naming comes from ControlSchema, statements from
    the dialect, and catalog inspection is delegated to the RBAC gateway. The
    two former SQL joins are done in Python over these small control tables.
    """

    def __init__(self, client, control_schema=None, dialect=None, gateway=None):
        """Initialize the component."""
        self.client = client
        self.schema_config = control_schema or ControlSchema.from_env()
        self.dialect = dialect or SqlDialectFactory.create()
        # Catalog inspection is provider-specific, so it is delegated to the
        # RBAC gateway rather than done here.
        self.gateway = gateway
        self.prefix = "DB_"
        self.control_db = self.schema_config.database
        self.control_schema = self.schema_config.schema

    def _table(self, suffix: str, prefixed: bool = True) -> str:
        """Fully-qualified name of a governance control table."""
        return self.schema_config.table(f"{self.prefix}{suffix}" if prefixed else suffix)

    def _count(self, suffix: str, prefixed: bool = True) -> int:
        """Row count for a control table, 0 if it cannot be read."""
        try:
            sql, params = self.dialect.count_rows(self._table(suffix, prefixed))
            cursor, err = self.client.execute(sql, params)
            if err or not cursor:
                return 0
            rows = cursor.fetchall()
            if not rows:
                return 0
            row = rows[0]
            return int(row.get('CNT') or row.get('cnt') or 0)
        except DRIVER_ERRORS:
            return 0

    def _rows(self, suffix: str, prefixed: bool = True, **kwargs) -> list:
        """Read rows from a control table, [] if it cannot be read."""
        try:
            sql, params = self.dialect.select_rows(self._table(suffix, prefixed), **kwargs)
            cursor, err = self.client.execute(sql, params)
            if err or not cursor:
                return []
            return [dict(r) for r in cursor.fetchall()]
        except DRIVER_ERRORS as e:
            logger.error('Error reading %s: %s', suffix, str(e))
            return []

    def _insert(
            self, suffix: str, values: dict, key_columns: tuple,
            prefixed: bool = True) -> Optional[str]:
        """Insert or update one row. Returns an error message, or None on success."""
        sql, params = self.dialect.upsert_row(
            self._table(suffix, prefixed), key_columns=key_columns, values=values
        )
        _, err = self.client.execute(sql, params)
        return err

    def initialize_governance_tables(self) -> bool:
        """Seed governance control tables with default model data.
        Creation is handled by the AutoInitializer.
        """
        try:
            # 1. Seed ACCESS_HIERARCHY if empty
            count = self._count("ACCESS_HIERARCHY")

            if count == 0:
                logger.info("Seeding DB_ACCESS_HIERARCHY...")
                sql, params = self.dialect.insert_rows(
                    self._table("ACCESS_HIERARCHY"),
                    ("LAYER", "ACCESS_LEVEL", "PARENT_LAYER", "PARENT_ACCESS_LEVEL"),
                    DEFAULT_ACCESS_HIERARCHY,
                )
                self.client.execute(sql, params)

            # 2. Seed STANDARDIZED_ROLES if empty
            count_r = self._count("STANDARDIZED_ROLES")

            if count_r == 0:
                roles = seed_standard_roles_config()
                for r in roles:
                    self.save_standardized_role(
                        r['ROLE_ID'], r['LAYER'], r['ROLE_LEVEL'], r.get('DESCRIPTION'))

            # 3. Seed STANDARDIZED_GRANTS if empty
            count_g = self._count("STANDARDIZED_GRANTS")

            if count_g == 0:
                grants = seed_standard_grants_config()
                for g in grants:
                    self.save_standardized_grant(
                        g['GRANT_ID'], g['LAYER'], g['CHILD_LEVEL'], g['PARENT_LEVEL'], g.get(
                            'DESCRIPTION'))

            # 4. Seed ROLE_PERMISSIONS if empty
            count_p = self._count("ROLE_PERMISSIONS")

            if count_p == 0:
                for p in seed_standard_permissions_config():
                    self._insert(
                        "ROLE_PERMISSIONS",
                        {
                            "ROLE_PERMISSION_ID": f"PERM_{uuid.uuid4().hex[:8]}",
                            "ROLE_ID": p['ROLE_ID'],
                            "PRIVILEGE": p['PRIVILEGE'],
                            "CHILD_OBJECT_TYPE": p['CHILD_OBJECT_TYPE'],
                            "PRIVILEGE_TYPE": p['PRIVILEGE_TYPE'],
                        },
                        key_columns=("ROLE_PERMISSION_ID",),
                    )

            # 5. Seed SOD_CONFLICT_RULES if empty
            count_s = self._count("SOD_CONFLICT_RULES", prefixed=False)

            if count_s == 0:
                logger.info("Seeding SOD_CONFLICT_RULES...")
                for r1, r2, sev, desc in DEFAULT_SOD_RULES:
                    self._insert(
                        "SOD_CONFLICT_RULES",
                        {
                            "RULE_ID": f"RULE_{uuid.uuid4().hex[:8]}",
                            "ROLE_1": r1,
                            "ROLE_2": r2,
                            "SEVERITY": sev,
                            "DESCRIPTION": desc,
                        },
                        key_columns=("RULE_ID",),
                        prefixed=False,
                    )

            # 6. Seed MANAGED_DATABASES with the control database itself
            count_m = self._count("MANAGED_DATABASES")

            if count_m == 0:
                logger.info('Seeding %s into MANAGED_DATABASES...', self.control_db)
                seed_sql, seed_params = self.dialect.upsert_row(
                    self.schema_config.table(f"{self.prefix}MANAGED_DATABASES"),
                    key_columns=("DATABASE_NAME",),
                    values={"DATABASE_NAME": self.control_db},
                )
                self.client.execute(seed_sql, seed_params)

            return True
        except DRIVER_ERRORS as e:
            logger.error('Failed to seed governance tables: %s', str(e))
            return False

    def get_managed_databases(self) -> List[GovManagedDatabase]:
        """Fetch databases explicitly under management"""
        try:
            names = []
            for r in self._rows("MANAGED_DATABASES", columns=("DATABASE_NAME",)):
                name = r.get('DATABASE_NAME') or r.get('database_name')
                if name and name not in names:
                    names.append(name)
            return [GovManagedDatabase(database_name=n, is_managed=True) for n in names]
        except DRIVER_ERRORS:
            return []

    def get_unmanaged_databases(self) -> List[str]:
        """Fetch standard databases not yet managed"""
        try:
            if self.gateway is None:
                logger.error("No RBAC gateway available for catalog discovery")
                return []

            # Catalog inspection is provider-specific and lives in the gateway
            standard_dbs = self.gateway.list_databases()

            managed = {d.database_name for d in self.get_managed_databases()}

            # Exclude system DBs and Interlock's own metadata DB
            excluded = {"SNOWFLAKE", self.control_db}

            return [db for db in standard_dbs if db not in managed and db not in excluded]
        except DRIVER_ERRORS as e:
            logger.error('Error fetching unmanaged databases: %s', str(e))
            return []

    def list_schemas(self, database_name: str) -> List[str]:
        """Fetch schemas within a database via the provider gateway."""
        if self.gateway is None:
            logger.error("No RBAC gateway available for catalog discovery")
            return []
        try:
            return self.gateway.list_schemas(database_name)
        except DRIVER_ERRORS as e:
            logger.error('Error fetching schemas for %s: %s', database_name, str(e))
            return []

    def list_tables(self, database_name: str, schema_name: str) -> List[str]:
        """Fetch tables within a database schema via the provider gateway."""
        if self.gateway is None:
            logger.error("No RBAC gateway available for catalog discovery")
            return []
        try:
            return self.gateway.list_tables(database_name, schema_name)
        except DRIVER_ERRORS as e:
            logger.error(
                'Error fetching tables for %s.%s: %s', database_name, schema_name, str(e))
            return []

    def list_columns(self, database_name: str, schema_name: str, table_name: str) -> List[str]:
        """Fetch columns within a table via the provider gateway."""
        if self.gateway is None:
            logger.error("No RBAC gateway available for catalog discovery")
            return []
        try:
            return self.gateway.list_columns(database_name, schema_name, table_name)
        except DRIVER_ERRORS as e:
            logger.error(
                'Error fetching columns for %s.%s.%s: %s',
                database_name, schema_name, table_name, str(e))
            return []

    def _active_permissions_with_layer(self) -> List[Dict]:
        """Active role permissions joined to their role's layer and level.

        Both tables are small control tables, so they are read separately and
        joined here rather than in provider SQL.
        """
        roles = {
            r.get('ROLE_ID') or r.get('role_id'): r
            for r in self._rows("STANDARDIZED_ROLES", where={"IS_ACTIVE": True})
        }
        joined = []
        for perm in self._rows("ROLE_PERMISSIONS", where={"IS_ACTIVE": True}):
            role = roles.get(perm.get('ROLE_ID') or perm.get('role_id'))
            if role is None:
                continue
            joined.append({
                'LAYER': role.get('LAYER') or role.get('layer'),
                'ACCESS_LEVEL': role.get('ROLE_LEVEL') or role.get('role_level'),
                'PRIVILEGE_TYPE': perm.get('PRIVILEGE_TYPE') or perm.get('privilege_type'),
                'PRIVILEGE': perm.get('PRIVILEGE') or perm.get('privilege'),
                'CHILD_OBJECT_TYPE': perm.get('CHILD_OBJECT_TYPE') or perm.get('child_object_type'),
            })
        return joined

    def get_privilege_matrix(self) -> List[GovAccessPrivilege]:
        """Fetch standardized privilege mappings from ROLE_PERMISSIONS and STANDARDIZED_ROLES"""
        try:
            return [GovAccessPrivilege(
                layer=GovLayer(r['LAYER']),
                access_level=r['ACCESS_LEVEL'],
                privilege_type=GovPrivilegeType(r['PRIVILEGE_TYPE']),
                privilege=r['PRIVILEGE'],
                child_object_type=r['CHILD_OBJECT_TYPE'],
            ) for r in self._active_permissions_with_layer()]
        except DRIVER_ERRORS:
            return []

    def get_privileges_for_level(self, layer: str, access_level: str) -> list:
        """Fetch all possible available privileges for a specific layer to show in the UI"""
        try:
            # 1. Get standard privileges for this layer from the domain model
            # This serves as our "Catalog" since we removed the DB table
            available = []
            seen = set()

            for p_layer, _, p_type, priv, obj in STANDARD_PERMISSIONS:
                if p_layer == layer:
                    key = (priv, obj, p_type)
                    if key not in seen:
                        available.append({
                            'PRIVILEGE': priv,
                            'CHILD_OBJECT_TYPE': obj,
                            'PRIVILEGE_TYPE': p_type
                        })
                        seen.add(key)

            # 2. Mix in any bespoke ones currently in the DB for this layer
            for r in self._active_permissions_with_layer():
                if r['LAYER'] != layer:
                    continue
                key = (r['PRIVILEGE'], r['CHILD_OBJECT_TYPE'], r['PRIVILEGE_TYPE'])
                if key not in seen:
                    available.append({
                        'PRIVILEGE': r['PRIVILEGE'],
                        'CHILD_OBJECT_TYPE': r['CHILD_OBJECT_TYPE'],
                        'PRIVILEGE_TYPE': r['PRIVILEGE_TYPE'],
                    })
                    seen.add(key)

            return sorted(available, key=lambda x: x['PRIVILEGE'])
        except DRIVER_ERRORS as e:
            logger.error('Error fetching privileges for %s/%s: %s', layer, access_level, str(e))
            return []

    def get_role_permissions(self, role_id: str) -> list:
        """Fetch permissions assigned to a specific role"""
        try:
            return self._rows(
                "ROLE_PERMISSIONS",
                columns=(
                    "ROLE_PERMISSION_ID", "PRIVILEGE", "CHILD_OBJECT_TYPE",
                    "PRIVILEGE_TYPE", "IS_ACTIVE"),
                where={"ROLE_ID": role_id, "IS_ACTIVE": True},
                order_by=("PRIVILEGE_TYPE", "PRIVILEGE", "CHILD_OBJECT_TYPE"),
            )
        except DRIVER_ERRORS as e:
            logger.error('Error fetching role permissions for %s: %s', role_id, str(e))
            return []

    def save_role_permission(
        self, role_id: str, privilege: str, child_object_type: Optional[str] = None,
        privilege_type: Optional[str] = None
    ) -> bool:
        """Add a permission to a role"""
        try:
            perm_id = f"ROLEPERM_{uuid.uuid4().hex[:12].upper()}"

            err = self._insert(
                "ROLE_PERMISSIONS",
                {
                    "ROLE_PERMISSION_ID": perm_id,
                    "ROLE_ID": role_id,
                    "PRIVILEGE": privilege,
                    "CHILD_OBJECT_TYPE": child_object_type,
                    "PRIVILEGE_TYPE": privilege_type,
                    "IS_ACTIVE": True,
                },
                key_columns=("ROLE_PERMISSION_ID",),
            )
            if err:
                logger.error('Error saving role permission: %s', err)
                return False

            self._audit_change(
                "ROLE_PERMISSION", perm_id,
                "ADD", f"Added permission {privilege} to role {role_id}")
            return True
        except DRIVER_ERRORS as e:
            logger.error('Failed to save role permission: %s', str(e))
            return False

    def delete_role_permissions(self, role_id: str) -> bool:
        """Delete all permissions for a role"""
        try:
            sql, params = self.dialect.delete_rows(
                self._table("ROLE_PERMISSIONS"), {"ROLE_ID": role_id}
            )
            _, err = self.client.execute(sql, params)
            if err:
                logger.error('Error deleting role permissions: %s', err)
                return False

            self._audit_change("ROLE_PERMISSION", role_id, "DELETE_ALL", "Removed all permissions")
            return True
        except DRIVER_ERRORS as e:
            logger.error('Failed to delete role permissions: %s', str(e))
            return False

    def get_standardized_account_role_mappings(self) -> list:
        """Fetch the account-role mappings configured for standardized role levels.

        Deploy applies these to every managed database, granting the
        database-level instance of ROLE_ID (e.g. TEST_DB__SCH_WRITER) to the
        mapped account role - the standardized alternative to granting each
        database's roles to account roles one at a time.
        """
        try:
            return self._rows(
                "STANDARDIZED_ACCOUNT_ROLE_MAPPING",
                columns=("MAPPING_ID", "ROLE_ID", "ACCOUNT_ROLE_NAME", "IS_ACTIVE"),
                where={"IS_ACTIVE": True},
                order_by=("ROLE_ID", "ACCOUNT_ROLE_NAME"),
            )
        except DRIVER_ERRORS as e:
            logger.error('Error fetching standardized account role mappings: %s', str(e))
            return []

    def save_standardized_account_role_mapping(
            self, role_id: str, account_role_name: str) -> Optional[str]:
        """Map a standardized role level to an account role.

        Returns the generated mapping id, or None on failure.
        """
        try:
            mapping_id = f"ACCTMAP_{uuid.uuid4().hex[:12].upper()}"

            err = self._insert(
                "STANDARDIZED_ACCOUNT_ROLE_MAPPING",
                {
                    "MAPPING_ID": mapping_id,
                    "ROLE_ID": role_id,
                    "ACCOUNT_ROLE_NAME": account_role_name,
                    "IS_ACTIVE": True,
                },
                key_columns=("MAPPING_ID",),
            )
            if err:
                logger.error('Error saving account role mapping: %s', err)
                return None

            self._audit_change(
                "ACCOUNT_ROLE_MAPPING", mapping_id,
                "ADD", f"Mapped {role_id} to account role {account_role_name}")
            return mapping_id
        except DRIVER_ERRORS as e:
            logger.error('Failed to save account role mapping: %s', str(e))
            return None

    def delete_standardized_account_role_mapping(self, mapping_id: str) -> bool:
        """Remove a standardized role level -> account role mapping."""
        try:
            sql, params = self.dialect.delete_rows(
                self._table("STANDARDIZED_ACCOUNT_ROLE_MAPPING"), {"MAPPING_ID": mapping_id}
            )
            _, err = self.client.execute(sql, params)
            if err:
                logger.error('Error deleting account role mapping %s: %s', mapping_id, err)
                return False

            self._audit_change("ACCOUNT_ROLE_MAPPING", mapping_id, "DELETE", None)
            return True
        except DRIVER_ERRORS as e:
            logger.error('Failed to delete account role mapping: %s', str(e))
            return False

    def has_permission_config(self) -> bool:
        """Check if any permissions are configured for standardized roles"""
        try:
            sql, params = self.dialect.count_rows(
                self._table("ROLE_PERMISSIONS"), where={"IS_ACTIVE": True}
            )
            cursor, err = self.client.execute(sql, params)
            if err or not cursor:
                return False

            row = cursor.fetchone()
            if row:
                return int(row.get('CNT') or row.get('cnt') or 0) > 0
            return False
        except DRIVER_ERRORS as e:
            logger.error('Error checking permission config: %s', str(e))
            return False

    def get_permission_counts(self) -> Dict:
        """Get counts of total permissions configured for database and schema roles"""
        try:
            joined = self._active_permissions_with_layer()
            db_configured = sum(1 for r in joined if r['LAYER'] == 'DATABASE')
            schema_configured = sum(1 for r in joined if r['LAYER'] == 'SCHEMA')

            # Total is now the same as configured
            # (DB_ROLE_PERMISSIONS is the single source of truth)
            return {
                'db_roles_with_perms': db_configured,
                'schema_roles_with_perms': schema_configured,
                'db_total': db_configured,
                'schema_total': schema_configured
            }
        except DRIVER_ERRORS as e:
            logger.error('Error getting permission counts: %s', str(e))
            return {
                'db_roles_with_perms': 0, 'schema_roles_with_perms': 0,
                'db_total': 0, 'schema_total': 0}

    def get_access_hierarchy(self) -> List[GovAccessHierarchyNode]:
        """Fetch standardized hierarchy mappings"""
        try:
            rows = self._rows(
                "ACCESS_HIERARCHY",
                columns=("LAYER", "ACCESS_LEVEL", "PARENT_LAYER", "PARENT_ACCESS_LEVEL"),
            )
            return [GovAccessHierarchyNode(
                layer=GovLayer(r.get('LAYER') or r.get('layer')),
                access_level=r.get('ACCESS_LEVEL') or r.get('access_level'),
                parent_layer=r.get('PARENT_LAYER') or r.get('parent_layer'),
                parent_access_level=r.get('PARENT_ACCESS_LEVEL') or r.get('parent_access_level')
            ) for r in rows]
        except DRIVER_ERRORS:
            return []

    def update_managed_database(self, db_name: str, is_managed: bool) -> bool:
        """Toggle database management status"""
        try:
            table = self.schema_config.table(f"{self.prefix}MANAGED_DATABASES")
            if is_managed:
                # Insert only if absent, so re-managing an existing database is a no-op
                sql, params = self.dialect.upsert_row(
                    table,
                    key_columns=("DATABASE_NAME",),
                    values={"DATABASE_NAME": db_name},
                )
            else:
                sql, params = self.dialect.delete_rows(table, {"DATABASE_NAME": db_name})

            _, err = self.client.execute(sql, params)

            if err:
                logger.error('Error updating managed database %s: %s', db_name, err)
                return False
            return True
        except DRIVER_ERRORS as e:
            logger.error('Failed to update managed database %s: %s', db_name, str(e))
            return False

    def get_standardized_roles_config(self) -> list:
        """Fetch the account-wide standardized role configuration"""
        try:
            return self._rows(
                "STANDARDIZED_ROLES",
                columns=(
                    "ROLE_ID", "LAYER", "ROLE_LEVEL", "DESCRIPTION",
                    "IS_ACTIVE", "CREATED_AT", "UPDATED_AT"),
                order_by=("LAYER", "ROLE_LEVEL"),
            )
        except DRIVER_ERRORS as e:
            logger.error('Error fetching standardized roles: %s', str(e))
            return []

    def get_standardized_grants_config(self) -> list:
        """Fetch the account-wide standardized grant configuration"""
        try:
            return self._rows(
                "STANDARDIZED_GRANTS",
                columns=(
                    "GRANT_ID", "LAYER", "CHILD_LEVEL", "PARENT_LEVEL",
                    "DESCRIPTION", "IS_ACTIVE", "CREATED_AT", "UPDATED_AT"),
                order_by=("LAYER", "CHILD_LEVEL", "PARENT_LEVEL"),
            )
        except DRIVER_ERRORS as e:
            logger.error('Error fetching standardized grants: %s', str(e))
            return []

    def save_standardized_role(
            self, role_id: str, layer: str, role_level: str,
            description: Optional[str] = None, is_active: bool = True,
            reason: Optional[str] = None) -> bool:
        """Save or update a standardized role with audit trail"""
        try:
            existing = self._rows(
                "STANDARDIZED_ROLES", columns=("ROLE_ID",), where={"ROLE_ID": role_id}
            )
            action = "UPDATE" if existing else "ADD"

            err = self._insert(
                "STANDARDIZED_ROLES",
                {
                    "ROLE_ID": role_id,
                    "LAYER": layer,
                    "ROLE_LEVEL": role_level,
                    "DESCRIPTION": description or '',
                    "IS_ACTIVE": is_active,
                },
                key_columns=("ROLE_ID",),
            )
            if err:
                logger.error('Error saving role %s: %s', role_id, err)
                return False

            # Audit trail
            self._audit_change("ROLE", role_id, action, reason)
            return True
        except DRIVER_ERRORS as e:
            logger.error('Failed to save standardized role: %s', str(e))
            return False

    def save_standardized_grant(
            self, grant_id: str, layer: str, child_level: str, parent_level: str,
            description: Optional[str] = None, is_active: bool = True,
            reason: Optional[str] = None) -> bool:
        """Save or update a standardized grant with audit trail"""
        try:
            existing = self._rows(
                "STANDARDIZED_GRANTS", columns=("GRANT_ID",), where={"GRANT_ID": grant_id}
            )
            action = "UPDATE" if existing else "ADD"

            err = self._insert(
                "STANDARDIZED_GRANTS",
                {
                    "GRANT_ID": grant_id,
                    "LAYER": layer,
                    "CHILD_LEVEL": child_level,
                    "PARENT_LEVEL": parent_level,
                    "DESCRIPTION": description or '',
                    "IS_ACTIVE": is_active,
                },
                key_columns=("GRANT_ID",),
            )
            if err:
                logger.error('Error saving grant %s: %s', grant_id, err)
                return False

            # Audit trail
            self._audit_change("GRANT", grant_id, action, reason)
            return True
        except DRIVER_ERRORS as e:
            logger.error('Failed to save standardized grant: %s', str(e))
            return False

    def toggle_standardized_role_active(
            self, role_id: str, is_active: bool, reason: Optional[str] = None) -> bool:
        """Toggle a standardized role's active status with audit trail"""
        try:
            sql, params = self.dialect.update_rows(
                self._table("STANDARDIZED_ROLES"),
                values={"IS_ACTIVE": is_active},
                where={"ROLE_ID": role_id},
                touch_updated_at=True,
            )
            _, err = self.client.execute(sql, params)
            if err:
                logger.error('Error toggling role %s: %s', role_id, err)
                return False

            action = "ACTIVATE" if is_active else "DEACTIVATE"
            self._audit_change("ROLE", role_id, action, reason)
            return True
        except DRIVER_ERRORS as e:
            logger.error('Failed to toggle standardized role: %s', str(e))
            return False

    def delete_standardized_role(self, role_id: str, reason: Optional[str] = None) -> bool:
        """Delete a standardized role with audit trail"""
        try:
            sql, params = self.dialect.delete_rows(
                self._table("STANDARDIZED_ROLES"), {"ROLE_ID": role_id}
            )
            _, err = self.client.execute(sql, params)
            if err:
                logger.error('Error deleting role %s: %s', role_id, err)
                return False

            self._audit_change("ROLE", role_id, "DELETE", reason)
            return True
        except DRIVER_ERRORS as e:
            logger.error('Failed to delete standardized role: %s', str(e))
            return False

    def delete_standardized_grant(self, grant_id: str, reason: Optional[str] = None) -> bool:
        """Delete a standardized grant with audit trail"""
        try:
            sql, params = self.dialect.delete_rows(
                self._table("STANDARDIZED_GRANTS"), {"GRANT_ID": grant_id}
            )
            _, err = self.client.execute(sql, params)
            if err:
                logger.error('Error deleting grant %s: %s', grant_id, err)
                return False

            self._audit_change("GRANT", grant_id, "DELETE", reason)
            return True
        except DRIVER_ERRORS as e:
            logger.error('Failed to delete standardized grant: %s', str(e))
            return False

    def get_standardized_audit_trail(self, limit: int = 100) -> list:
        """Fetch audit trail for standardized model changes"""
        try:
            return self._rows(
                "STANDARDIZED_AUDIT",
                columns=(
                    "AUDIT_ID", "OBJECT_TYPE", "OBJECT_ID", "ACTION",
                    "CHANGED_BY", "CHANGED_AT", "REASON"),
                order_by="CHANGED_AT",
                descending=True,
                limit=limit,
            )
        except DRIVER_ERRORS as e:
            logger.error('Error fetching audit trail: %s', str(e))
            return []

    def _audit_change(
            self, object_type: str, object_id: str, action: str,
            reason: Optional[str] = None) -> bool:
        """Record a change to the standardized model"""
        try:
            audit_id = f"AUDIT_{uuid.uuid4().hex[:12].upper()}"
            current_user = "SYSTEM"  # Would be passed from context in real implementation

            err = self._insert(
                "STANDARDIZED_AUDIT",
                {
                    "AUDIT_ID": audit_id,
                    "OBJECT_TYPE": object_type,
                    "OBJECT_ID": object_id,
                    "ACTION": action,
                    "CHANGED_BY": current_user,
                    "REASON": reason or '',
                },
                key_columns=("AUDIT_ID",),
            )
            if err:
                logger.warning('Failed to record audit entry: %s', err)
                return False
            return True
        except DRIVER_ERRORS as e:
            logger.error('Error recording audit change: %s', str(e))
            return False
