"""Governance Repository - Persistence for Database Role Governance"""

import logging
from typing import List, Optional, Dict
from src.domain.rbac.contracts import GovernanceRepository
from src.domain.rbac.governance_models import (
    GovAccessPrivilege,
    GovAccessHierarchyNode,
    GovManagedDatabase,
    GovLayer,
    GovPrivilegeType
)

logger = logging.getLogger(__name__)

class GovernanceRepositoryImpl(GovernanceRepository):
    """
    Implementation of GovernanceRepository using Snowflake.
    Operates on INTERLOCK_DB.INTERLOCK_CONTROLS.
    """

    def __init__(self, client):
        self.client = client
        self.control_db = "INTERLOCK_DB"
        self.control_schema = "INTERLOCK_CONTROLS"
        self.prefix = "DB_"

    def initialize_governance_tables(self) -> bool:
        """Seed governance control tables with default model data.
        Creation is handled by the AutoInitializer.
        """
        try:
            # 1. Seed ACCESS_HIERARCHY if empty
            cursor, _ = self.client.execute(f"SELECT COUNT(*) as CNT FROM {self.control_db}.{self.control_schema}.{self.prefix}ACCESS_HIERARCHY")
            count = 0
            if cursor:
                rows = cursor.fetchall()
                if rows:
                    count = rows[0].get('CNT') or rows[0].get('cnt') or 0

            if count == 0:
                logger.info("Seeding DB_ACCESS_HIERARCHY...")
                self.client.execute(f"""
                    INSERT INTO {self.control_db}.{self.control_schema}.{self.prefix}ACCESS_HIERARCHY
                    VALUES
                        ('DATABASE', 'OWNER', 'PLATFORM', NULL),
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
                        ('SCHEMA', 'METADATA', 'SCHEMA', 'READER')
                """)

            # 2. Seed STANDARDIZED_ROLES if empty
            cursor, _ = self.client.execute(f"SELECT COUNT(*) as CNT FROM {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_ROLES")
            count_r = 0
            if cursor:
                rows = cursor.fetchall()
                if rows:
                    count_r = rows[0].get('CNT') or rows[0].get('cnt') or 0

            if count_r == 0:
                from src.domain.rbac.standard_model import seed_standard_roles_config
                roles = seed_standard_roles_config()
                for r in roles:
                    self.save_standardized_role(r['ROLE_ID'], r['LAYER'], r['ROLE_LEVEL'], r.get('DESCRIPTION'))

            # 3. Seed STANDARDIZED_GRANTS if empty
            cursor, _ = self.client.execute(f"SELECT COUNT(*) as CNT FROM {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_GRANTS")
            count_g = 0
            if cursor:
                rows = cursor.fetchall()
                if rows:
                    count_g = rows[0].get('CNT') or rows[0].get('cnt') or 0

            if count_g == 0:
                from src.domain.rbac.standard_model import seed_standard_grants_config
                grants = seed_standard_grants_config()
                for g in grants:
                    self.save_standardized_grant(g['GRANT_ID'], g['LAYER'], g['CHILD_LEVEL'], g['PARENT_LEVEL'], g.get('DESCRIPTION'))

            # 4. Seed ROLE_PERMISSIONS if empty
            cursor, _ = self.client.execute(f"SELECT COUNT(*) as CNT FROM {self.control_db}.{self.control_schema}.{self.prefix}ROLE_PERMISSIONS")
            count_p = 0
            if cursor:
                rows = cursor.fetchall()
                if rows:
                    count_p = rows[0].get('CNT') or rows[0].get('cnt') or 0

            if count_p == 0:
                from src.domain.rbac.standard_model import seed_standard_permissions_config
                perms = seed_standard_permissions_config()
                for p in perms:
                    # Use unique ID generation for permissions
                    import uuid
                    pid = str(uuid.uuid4())[:8]
                    self.client.execute(f"""
                        INSERT INTO {self.control_db}.{self.control_schema}.{self.prefix}ROLE_PERMISSIONS 
                        (ROLE_PERMISSION_ID, ROLE_ID, PRIVILEGE, CHILD_OBJECT_TYPE, PRIVILEGE_TYPE)
                        VALUES ('PERM_{pid}', '{p['ROLE_ID']}', '{p['PRIVILEGE']}', 
                                {'NULL' if p['CHILD_OBJECT_TYPE'] is None else f"'{p['CHILD_OBJECT_TYPE']}'"}, 
                                '{p['PRIVILEGE_TYPE']}')
                    """)

            # 5. Seed SOD_CONFLICT_RULES if empty
            cursor, _ = self.client.execute(f"SELECT COUNT(*) as CNT FROM {self.control_db}.{self.control_schema}.SOD_CONFLICT_RULES")
            count_s = 0
            if cursor:
                rows = cursor.fetchall()
                if rows:
                    count_s = rows[0].get('CNT') or rows[0].get('cnt') or 0

            if count_s == 0:
                logger.info("Seeding SOD_CONFLICT_RULES...")
                import uuid
                rules = [
                    ('SYSADMIN', 'SECURITYADMIN', 'CRITICAL', 'Cannot hold both System Admin and Security Admin roles'),
                    ('ACCOUNTADMIN', 'SECURITYADMIN', 'CRITICAL', 'Account Admin and Security Admin should be separate'),
                    ('DB_OWNER', 'SEC_AUDIT', 'HIGH', 'Database Owner cannot also be the Security Auditor'),
                    ('DATA_ENG', 'DATA_ANALYST', 'MEDIUM', 'Data Engineer and Data Analyst separation for production data')
                ]
                for r1, r2, sev, desc in rules:
                    rid = str(uuid.uuid4())[:8]
                    self.client.execute(f"""
                        INSERT INTO {self.control_db}.{self.control_schema}.SOD_CONFLICT_RULES (RULE_ID, ROLE_1, ROLE_2, SEVERITY, DESCRIPTION)
                        VALUES ('RULE_{rid}', '{r1}', '{r2}', '{sev}', '{desc}')
                    """)

            # 6. Seed MANAGED_DATABASES with the control database itself
            cursor, _ = self.client.execute(f"SELECT COUNT(*) as CNT FROM {self.control_db}.{self.control_schema}.{self.prefix}MANAGED_DATABASES")
            count_m = 0
            if cursor:
                rows = cursor.fetchall()
                if rows:
                    count_m = rows[0].get('CNT') or rows[0].get('cnt') or 0

            if count_m == 0:
                logger.info(f"Seeding {self.control_db} into MANAGED_DATABASES...")
                self.client.execute(f"INSERT INTO {self.control_db}.{self.control_schema}.{self.prefix}MANAGED_DATABASES (DATABASE_NAME) VALUES ('{self.control_db}')")

            return True
        except Exception as e:
            logger.error(f"Failed to seed governance tables: {str(e)}")
            return False

    def get_managed_databases(self) -> List[GovManagedDatabase]:
        """Fetch databases explicitly under management"""
        try:
            cursor, err = self.client.execute(f"SELECT DISTINCT DATABASE_NAME FROM {self.control_db}.{self.control_schema}.{self.prefix}MANAGED_DATABASES")
            if err or not cursor:
                return []
            
            rows = cursor.fetchall()
            return [GovManagedDatabase(
                database_name=r.get('DATABASE_NAME') or r.get('database_name'), 
                is_managed=True
            ) for r in rows if (r.get('DATABASE_NAME') or r.get('database_name'))]
        except Exception:
            return []

    def get_unmanaged_databases(self) -> List[str]:
        """Fetch standard databases not yet managed"""
        try:
            # Get all databases accessible to the current role
            cursor, err = self.client.execute("SHOW DATABASES")
            if err or not cursor:
                logger.error(f"Failed to fetch databases from Snowflake: {err}")
                return []
            
            rows = cursor.fetchall()
            
            # Extract standard databases only
            standard_dbs = []
            for r in rows:
                # Handle potential case sensitivity or column naming differences
                name = r.get('NAME') or r.get('name')
                kind = r.get('KIND') or r.get('kind')
                
                # Check if it's a standard database (not a share or system internal)
                # SHARED databases do not support DATABASE ROLE creation
                if name and kind == 'STANDARD':
                    standard_dbs.append(name)
            
            managed = {d.database_name for d in self.get_managed_databases()}
            
            # Exclude system DBs and Interlock's own metadata DB
            excluded = {"SNOWFLAKE", "INTERLOCK_DB"}
            
            return [db for db in standard_dbs if db not in managed and db not in excluded]
        except Exception as e:
            logger.error(f"Error fetching unmanaged databases: {str(e)}")
            return []

    def get_privilege_matrix(self) -> List[GovAccessPrivilege]:
        """Fetch standardized privilege mappings from ROLE_PERMISSIONS and STANDARDIZED_ROLES"""
        try:
            sql = f"""
                SELECT sr.LAYER, sr.ROLE_LEVEL as ACCESS_LEVEL, rp.PRIVILEGE_TYPE, rp.PRIVILEGE, rp.CHILD_OBJECT_TYPE 
                FROM {self.control_db}.{self.control_schema}.{self.prefix}ROLE_PERMISSIONS rp
                JOIN {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_ROLES sr
                    ON rp.ROLE_ID = sr.ROLE_ID
                WHERE rp.IS_ACTIVE = TRUE AND sr.IS_ACTIVE = TRUE
            """
            cursor, err = self.client.execute(sql)
            if err or not cursor:
                return []

            rows = cursor.fetchall()
            return [GovAccessPrivilege(
                layer=GovLayer(r.get('LAYER') or r.get('layer')),
                access_level=r.get('ACCESS_LEVEL') or r.get('access_level'),
                privilege_type=GovPrivilegeType(r.get('PRIVILEGE_TYPE') or r.get('privilege_type')),
                privilege=r.get('PRIVILEGE') or r.get('privilege'),
                child_object_type=r.get('CHILD_OBJECT_TYPE') or r.get('child_object_type')
            ) for r in rows]
        except Exception:
            return []

    def get_privileges_for_level(self, layer: str, access_level: str) -> list:
        """Fetch all possible available privileges for a specific layer to show in the UI"""
        try:
            from src.domain.rbac.standard_model import STANDARD_PERMISSIONS
            
            # 1. Get standard privileges for this layer from the domain model
            # This serves as our "Catalog" since we removed the DB table
            available = []
            seen = set()
            
            for p_layer, p_level, p_type, priv, obj in STANDARD_PERMISSIONS:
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
            cursor, err = self.client.execute(f"""
                SELECT DISTINCT rp.PRIVILEGE, rp.CHILD_OBJECT_TYPE, rp.PRIVILEGE_TYPE
                FROM {self.control_db}.{self.control_schema}.{self.prefix}ROLE_PERMISSIONS rp
                JOIN {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_ROLES sr
                    ON rp.ROLE_ID = sr.ROLE_ID
                WHERE sr.LAYER = '{layer}' AND rp.IS_ACTIVE = TRUE
            """)
            
            if not err and cursor:
                for r in cursor.fetchall():
                    priv, obj, p_type = r.get('PRIVILEGE'), r.get('CHILD_OBJECT_TYPE'), r.get('PRIVILEGE_TYPE')
                    key = (priv, obj, p_type)
                    if key not in seen:
                        available.append({
                            'PRIVILEGE': priv,
                            'CHILD_OBJECT_TYPE': obj,
                            'PRIVILEGE_TYPE': p_type
                        })
                        seen.add(key)

            return sorted(available, key=lambda x: x['PRIVILEGE'])
        except Exception as e:
            logger.error(f"Error fetching privileges for {layer}/{access_level}: {str(e)}")
            return []

    def get_role_permissions(self, role_id: str) -> list:
        """Fetch permissions assigned to a specific role"""
        try:
            cursor, err = self.client.execute(f"""
                SELECT ROLE_PERMISSION_ID, PRIVILEGE, CHILD_OBJECT_TYPE, PRIVILEGE_TYPE, IS_ACTIVE
                FROM {self.control_db}.{self.control_schema}.{self.prefix}ROLE_PERMISSIONS
                WHERE ROLE_ID = '{role_id}' AND IS_ACTIVE = TRUE
                ORDER BY PRIVILEGE_TYPE, PRIVILEGE, CHILD_OBJECT_TYPE
            """)
            if err or not cursor:
                return []

            rows = cursor.fetchall()
            return [dict(r) for r in rows]
        except Exception as e:
            logger.error(f"Error fetching role permissions for {role_id}: {str(e)}")
            return []

    def save_role_permission(self, role_id: str, privilege: str, child_object_type: Optional[str] = None, privilege_type: Optional[str] = None) -> bool:
        """Add a permission to a role"""
        try:
            import uuid
            perm_id = f"ROLEPERM_{uuid.uuid4().hex[:12].upper()}"

            sql = f"""
                INSERT INTO {self.control_db}.{self.control_schema}.{self.prefix}ROLE_PERMISSIONS
                (ROLE_PERMISSION_ID, ROLE_ID, PRIVILEGE, CHILD_OBJECT_TYPE, PRIVILEGE_TYPE, IS_ACTIVE)
                VALUES ('{perm_id}', '{role_id}', '{privilege}', {f"'{child_object_type}'" if child_object_type else "NULL"}, {f"'{privilege_type}'" if privilege_type else "NULL"}, TRUE)
            """
            _, err = self.client.execute(sql)
            if err:
                logger.error(f"Error saving role permission: {err}")
                return False

            self._audit_change("ROLE_PERMISSION", perm_id, "ADD", f"Added permission {privilege} to role {role_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to save role permission: {str(e)}")
            return False

    def delete_role_permissions(self, role_id: str) -> bool:
        """Delete all permissions for a role"""
        try:
            sql = f"DELETE FROM {self.control_db}.{self.control_schema}.{self.prefix}ROLE_PERMISSIONS WHERE ROLE_ID = '{role_id}'"
            _, err = self.client.execute(sql)
            if err:
                logger.error(f"Error deleting role permissions: {err}")
                return False

            self._audit_change("ROLE_PERMISSION", role_id, "DELETE_ALL", "Removed all permissions")
            return True
        except Exception as e:
            logger.error(f"Failed to delete role permissions: {str(e)}")
            return False

    def has_permission_config(self) -> bool:
        """Check if any permissions are configured for standardized roles"""
        try:
            cursor, err = self.client.execute(f"""
                SELECT COUNT(*) as cnt
                FROM {self.control_db}.{self.control_schema}.{self.prefix}ROLE_PERMISSIONS
                WHERE IS_ACTIVE = TRUE
            """)
            if err or not cursor:
                return False

            row = cursor.fetchone()
            if row:
                count = row.get('CNT') or row.get('cnt') or 0
                return count > 0
            return False
        except Exception as e:
            logger.error(f"Error checking permission config: {str(e)}")
            return False

    def get_permission_counts(self) -> Dict:
        """Get counts of total permissions configured for database and schema roles"""
        try:
            # Count configured permissions from DB_ROLE_PERMISSIONS (single source of truth)
            cursor_configured, err = self.client.execute(f"""
                SELECT
                    SUM(CASE WHEN sr.LAYER = 'DATABASE' THEN 1 ELSE 0 END) as db_perms_configured,
                    SUM(CASE WHEN sr.LAYER = 'SCHEMA' THEN 1 ELSE 0 END) as schema_perms_configured
                FROM {self.control_db}.{self.control_schema}.{self.prefix}ROLE_PERMISSIONS rp
                JOIN {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_ROLES sr
                    ON rp.ROLE_ID = sr.ROLE_ID
                WHERE rp.IS_ACTIVE = TRUE AND sr.IS_ACTIVE = TRUE
            """)

            db_configured = 0
            schema_configured = 0
            if cursor_configured and not err:
                row = cursor_configured.fetchone()
                if row:
                    db_configured = row.get('DB_PERMS_CONFIGURED') or row.get('db_perms_configured') or 0
                    schema_configured = row.get('SCHEMA_PERMS_CONFIGURED') or row.get('schema_perms_configured') or 0

            # Total is now the same as configured (DB_ROLE_PERMISSIONS is the single source of truth)
            return {
                'db_roles_with_perms': db_configured,
                'schema_roles_with_perms': schema_configured,
                'db_total': db_configured,
                'schema_total': schema_configured
            }
        except Exception as e:
            logger.error(f"Error getting permission counts: {str(e)}")
            return {'db_roles_with_perms': 0, 'schema_roles_with_perms': 0, 'db_total': 0, 'schema_total': 0}

    def get_access_hierarchy(self) -> List[GovAccessHierarchyNode]:
        """Fetch standardized hierarchy mappings"""
        try:
            cursor, err = self.client.execute(f"SELECT LAYER, ACCESS_LEVEL, PARENT_LAYER, PARENT_ACCESS_LEVEL FROM {self.control_db}.{self.control_schema}.{self.prefix}ACCESS_HIERARCHY")
            if err or not cursor:
                return []
            
            rows = cursor.fetchall()
            return [GovAccessHierarchyNode(
                layer=GovLayer(r.get('LAYER') or r.get('layer')),
                access_level=r.get('ACCESS_LEVEL') or r.get('access_level'),
                parent_layer=r.get('PARENT_LAYER') or r.get('parent_layer'),
                parent_access_level=r.get('PARENT_ACCESS_LEVEL') or r.get('parent_access_level')
            ) for r in rows]
        except Exception:
            return []

    def update_managed_database(self, db_name: str, is_managed: bool) -> bool:
        """Toggle database management status"""
        try:
            # Escape single quotes in database name for SQL safety
            escaped_db_name = db_name.replace("'", "''")
            if is_managed:
                sql = f"""
                    MERGE INTO {self.control_db}.{self.control_schema}.{self.prefix}MANAGED_DATABASES AS target
                    USING (SELECT '{escaped_db_name}' AS DB_NAME) AS source
                    ON target.DATABASE_NAME = source.DB_NAME
                    WHEN NOT MATCHED THEN INSERT (DATABASE_NAME) VALUES (source.DB_NAME)
                """
            else:
                sql = f"DELETE FROM {self.control_db}.{self.control_schema}.{self.prefix}MANAGED_DATABASES WHERE DATABASE_NAME = '{escaped_db_name}'"

            _, err = self.client.execute(sql)

            if err:
                logger.error(f"Error updating managed database {db_name}: {err}")
                return False
            return True
        except Exception as e:
            logger.error(f"Failed to update managed database {db_name}: {str(e)}")
            return False

    def get_standardized_roles_config(self) -> list:
        """Fetch the account-wide standardized role configuration"""
        try:
            cursor, err = self.client.execute(f"""
                SELECT ROLE_ID, LAYER, ROLE_LEVEL, DESCRIPTION, IS_ACTIVE, CREATED_AT, UPDATED_AT
                FROM {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_ROLES
                ORDER BY LAYER, ROLE_LEVEL
            """)
            if err or not cursor:
                return []

            return [dict(r) for r in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error fetching standardized roles: {str(e)}")
            return []

    def get_standardized_grants_config(self) -> list:
        """Fetch the account-wide standardized grant configuration"""
        try:
            cursor, err = self.client.execute(f"""
                SELECT GRANT_ID, LAYER, CHILD_LEVEL, PARENT_LEVEL, DESCRIPTION, IS_ACTIVE, CREATED_AT, UPDATED_AT
                FROM {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_GRANTS
                ORDER BY LAYER, CHILD_LEVEL, PARENT_LEVEL
            """)
            if err or not cursor:
                return []

            return [dict(r) for r in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error fetching standardized grants: {str(e)}")
            return []

    def save_standardized_role(self, role_id: str, layer: str, role_level: str, description: Optional[str] = None, is_active: bool = True, reason: Optional[str] = None) -> bool:
        """Save or update a standardized role with audit trail"""
        try:
            # Check if role exists
            cursor, err = self.client.execute(f"""
                SELECT ROLE_ID FROM {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_ROLES
                WHERE ROLE_ID = '{role_id}'
            """)

            role_exists = cursor and cursor.fetchone()

            if role_exists:
                action = "UPDATE"
                sql = f"""
                    UPDATE {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_ROLES
                    SET LAYER = '{layer}', ROLE_LEVEL = '{role_level}', DESCRIPTION = '{description or ''}', IS_ACTIVE = {is_active}, UPDATED_AT = CURRENT_TIMESTAMP()
                    WHERE ROLE_ID = '{role_id}'
                """
            else:
                action = "ADD"
                sql = f"""
                    INSERT INTO {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_ROLES
                    (ROLE_ID, LAYER, ROLE_LEVEL, DESCRIPTION, IS_ACTIVE)
                    VALUES ('{role_id}', '{layer}', '{role_level}', '{description or ''}', {is_active})
                """

            _, err = self.client.execute(sql)
            if err:
                logger.error(f"Error saving role {role_id}: {err}")
                return False

            # Audit trail
            self._audit_change("ROLE", role_id, action, reason)
            return True
        except Exception as e:
            logger.error(f"Failed to save standardized role: {str(e)}")
            return False

    def save_standardized_grant(self, grant_id: str, layer: str, child_level: str, parent_level: str, description: Optional[str] = None, is_active: bool = True, reason: Optional[str] = None) -> bool:
        """Save or update a standardized grant with audit trail"""
        try:
            # Check if grant exists
            cursor, err = self.client.execute(f"""
                SELECT GRANT_ID FROM {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_GRANTS
                WHERE GRANT_ID = '{grant_id}'
            """)

            grant_exists = cursor and cursor.fetchone()

            if grant_exists:
                action = "UPDATE"
                sql = f"""
                    UPDATE {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_GRANTS
                    SET LAYER = '{layer}', CHILD_LEVEL = '{child_level}', PARENT_LEVEL = '{parent_level}',
                        DESCRIPTION = '{description or ''}', IS_ACTIVE = {is_active}, UPDATED_AT = CURRENT_TIMESTAMP()
                    WHERE GRANT_ID = '{grant_id}'
                """
            else:
                action = "ADD"
                sql = f"""
                    INSERT INTO {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_GRANTS
                    (GRANT_ID, LAYER, CHILD_LEVEL, PARENT_LEVEL, DESCRIPTION, IS_ACTIVE)
                    VALUES ('{grant_id}', '{layer}', '{child_level}', '{parent_level}', '{description or ''}', {is_active})
                """

            _, err = self.client.execute(sql)
            if err:
                logger.error(f"Error saving grant {grant_id}: {err}")
                return False

            # Audit trail
            self._audit_change("GRANT", grant_id, action, reason)
            return True
        except Exception as e:
            logger.error(f"Failed to save standardized grant: {str(e)}")
            return False

    def toggle_standardized_role_active(self, role_id: str, is_active: bool, reason: Optional[str] = None) -> bool:
        """Toggle a standardized role's active status with audit trail"""
        try:
            sql = f"UPDATE {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_ROLES SET IS_ACTIVE = {is_active}, UPDATED_AT = CURRENT_TIMESTAMP() WHERE ROLE_ID = '{role_id}'"
            _, err = self.client.execute(sql)
            if err:
                logger.error(f"Error toggling role {role_id}: {err}")
                return False

            action = "ACTIVATE" if is_active else "DEACTIVATE"
            self._audit_change("ROLE", role_id, action, reason)
            return True
        except Exception as e:
            logger.error(f"Failed to toggle standardized role: {str(e)}")
            return False

    def delete_standardized_role(self, role_id: str, reason: Optional[str] = None) -> bool:
        """Delete a standardized role with audit trail"""
        try:
            sql = f"DELETE FROM {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_ROLES WHERE ROLE_ID = '{role_id}'"
            _, err = self.client.execute(sql)
            if err:
                logger.error(f"Error deleting role {role_id}: {err}")
                return False

            self._audit_change("ROLE", role_id, "DELETE", reason)
            return True
        except Exception as e:
            logger.error(f"Failed to delete standardized role: {str(e)}")
            return False

    def delete_standardized_grant(self, grant_id: str, reason: Optional[str] = None) -> bool:
        """Delete a standardized grant with audit trail"""
        try:
            sql = f"DELETE FROM {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_GRANTS WHERE GRANT_ID = '{grant_id}'"
            _, err = self.client.execute(sql)
            if err:
                logger.error(f"Error deleting grant {grant_id}: {err}")
                return False

            self._audit_change("GRANT", grant_id, "DELETE", reason)
            return True
        except Exception as e:
            logger.error(f"Failed to delete standardized grant: {str(e)}")
            return False

    def get_standardized_audit_trail(self, limit: int = 100) -> list:
        """Fetch audit trail for standardized model changes"""
        try:
            cursor, err = self.client.execute(f"""
                SELECT AUDIT_ID, OBJECT_TYPE, OBJECT_ID, ACTION, CHANGED_BY, CHANGED_AT, REASON
                FROM {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_AUDIT
                ORDER BY CHANGED_AT DESC
                LIMIT {limit}
            """)
            if err or not cursor:
                return []

            return [dict(r) for r in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error fetching audit trail: {str(e)}")
            return []

    def _audit_change(self, object_type: str, object_id: str, action: str, reason: Optional[str] = None) -> bool:
        """Record a change to the standardized model"""
        try:
            import uuid
            audit_id = f"AUDIT_{uuid.uuid4().hex[:12].upper()}"
            current_user = "SYSTEM"  # Would be passed from context in real implementation

            sql = f"""
                INSERT INTO {self.control_db}.{self.control_schema}.{self.prefix}STANDARDIZED_AUDIT
                (AUDIT_ID, OBJECT_TYPE, OBJECT_ID, ACTION, CHANGED_BY, REASON)
                VALUES ('{audit_id}', '{object_type}', '{object_id}', '{action}', '{current_user}', '{reason or ''}')
            """
            _, err = self.client.execute(sql)
            if err:
                logger.warning(f"Failed to record audit entry: {err}")
                return False
            return True
        except Exception as e:
            logger.error(f"Error recording audit change: {str(e)}")
            return False
