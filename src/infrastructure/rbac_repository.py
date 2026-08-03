"""RBAC Repository - Role persistence via Snowflake"""

from typing import List, Optional
import logging
from src.domain.rbac.contracts import RoleRepository, RoleBindingRepository, RoleDefinitionDTO, RoleBindingDTO
from src.infrastructure.databases.snowflake.snowflake_client import SnowflakeClient

logger = logging.getLogger(__name__)


class RoleRepositoryImpl(RoleRepository):
    """Repository for storing and retrieving role definitions from Snowflake"""

    def __init__(self, client: SnowflakeClient) -> None:
        self.client = client
        self.table = "INTERLOCK_DB.INTERLOCK_CONTROLS.RBAC_ROLE_DEFINITIONS"

    def save(self, entity: RoleDefinitionDTO) -> RoleDefinitionDTO:
        """Persist role to Snowflake"""
        try:
            logger.info(f"Saving role {entity.role_name} to {self.table}")
            sql = f"""
            MERGE INTO {self.table} t
            USING (SELECT
                '{entity.role_name}' as ROLE_ID,
                '{entity.role_name}' as ROLE_NAME,
                'CUSTOM' as ROLE_TYPE,
                '{entity.role_scope}' as ROLE_SCOPE,
                {f"'{entity.parent_role_name}'" if entity.parent_role_name else 'NULL'} as PARENT_ROLE,
                {f"'{entity.business_owner}'" if entity.business_owner else 'NULL'} as BUSINESS_OWNER,
                {str(entity.is_enabled).upper()} as IS_ENABLED
            ) s
            ON t.ROLE_ID = s.ROLE_ID
            WHEN MATCHED THEN UPDATE SET
                ROLE_SCOPE = s.ROLE_SCOPE,
                PARENT_ROLE = s.PARENT_ROLE,
                BUSINESS_OWNER = s.BUSINESS_OWNER,
                IS_ENABLED = s.IS_ENABLED,
                UPDATED_AT = CURRENT_TIMESTAMP
            WHEN NOT MATCHED THEN INSERT
                (ROLE_ID, ROLE_NAME, ROLE_TYPE, ROLE_SCOPE, PARENT_ROLE, BUSINESS_OWNER, IS_ENABLED)
                VALUES (s.ROLE_ID, s.ROLE_NAME, s.ROLE_TYPE, s.ROLE_SCOPE, s.PARENT_ROLE, s.BUSINESS_OWNER, s.IS_ENABLED)
            """
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Failed to save role {entity.role_name}: {error}")
                raise Exception(f"Snowflake error: {error}")

            logger.info(f"Successfully saved role {entity.role_name}")
            return entity
        except Exception as e:
            logger.error(f"Failed to save role {entity.role_name}: {str(e)}", exc_info=True)
            raise

    def find_all(self) -> List[RoleDefinitionDTO]:
        """Get all roles from Snowflake"""
        try:
            sql = f"SELECT ROLE_NAME, ROLE_SCOPE, PARENT_ROLE, BUSINESS_OWNER, IS_ENABLED FROM {self.table} ORDER BY ROLE_NAME"
            # Use cache for role list to reduce query frequency during UI interaction
            cursor, error = self.client.execute(sql, use_cache=True)

            if error:
                logger.error(f"Query error: {error}")
                return []

            roles = []
            if cursor:
                rows = cursor.fetchall()
                logger.info(f"[find_all] Got {len(rows)} rows from cursor")
                if rows:
                    logger.info(f"[find_all] First row type: {type(rows[0])}, content: {dict(rows[0])}")

                for row in rows:
                    # row is a Row object (dict-like), try to access as dict directly
                    try:
                        role_name = str(row['ROLE_NAME']) if 'ROLE_NAME' in row else ''
                        role_scope = str(row['ROLE_SCOPE']) if 'ROLE_SCOPE' in row else ''
                        parent_role_name = str(row['PARENT_ROLE']) if row.get('PARENT_ROLE') else None
                        business_owner = str(row['BUSINESS_OWNER']) if row.get('BUSINESS_OWNER') else None
                        is_enabled = bool(row.get('IS_ENABLED', True))

                        logger.info(f"[find_all] Parsed: {role_name}")
                        roles.append(RoleDefinitionDTO(
                            role_name=role_name,
                            role_scope=role_scope,
                            parent_role_name=parent_role_name,
                            business_owner=business_owner,
                            is_enabled=is_enabled,
                        ))
                    except Exception as row_error:
                        logger.error(f"[find_all] Error parsing row {row}: {row_error}")
            return roles
        except Exception as e:
            logger.error(f"Failed to fetch roles: {str(e)}", exc_info=True)
            return []

    def find_by_name(self, role_name: str) -> Optional[RoleDefinitionDTO]:
        """Find role by name"""
        try:
            sql = f"SELECT ROLE_NAME, ROLE_SCOPE, PARENT_ROLE, BUSINESS_OWNER, IS_ENABLED FROM {self.table} WHERE ROLE_NAME = '{role_name}' LIMIT 1"
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Query error: {error}")
                return None

            if cursor:
                rows = cursor.fetchall()
                logger.info(f"[find_by_name] Got {len(rows)} rows for {role_name}")
                if rows:
                    logger.info(f"[find_by_name] Row content: {dict(rows[0])}")
                if rows and len(rows) > 0:
                    row = rows[0]
                    # row is a Row object (dict-like)
                    try:
                        role_name_val = str(row['ROLE_NAME']) if 'ROLE_NAME' in row else ''
                        role_scope = str(row['ROLE_SCOPE']) if 'ROLE_SCOPE' in row else ''
                        parent_role_name = str(row['PARENT_ROLE']) if row.get('PARENT_ROLE') else None
                        business_owner = str(row['BUSINESS_OWNER']) if row.get('BUSINESS_OWNER') else None
                        is_enabled = bool(row.get('IS_ENABLED', True))

                        logger.info(f"[find_by_name] Successfully parsed {role_name_val}")
                        return RoleDefinitionDTO(
                            role_name=role_name_val,
                            role_scope=role_scope,
                            parent_role_name=parent_role_name,
                            business_owner=business_owner,
                            is_enabled=is_enabled,
                        )
                    except Exception as row_error:
                        logger.error(f"[find_by_name] Error parsing row: {row_error}")
            return None
        except Exception as e:
            logger.error(f"Failed to find role {role_name}: {str(e)}", exc_info=True)
            return None

    def delete(self, entity_id: str) -> bool:
        """Delete role by name"""
        try:
            sql = f"DELETE FROM {self.table} WHERE ROLE_NAME = '{entity_id}'"
            self.client.execute(sql)
            return True
        except Exception as e:
            logger.error(f"Failed to delete role {entity_id}: {str(e)}")
            return False

    def find_all_names(self) -> List[str]:
        """Get all role names"""
        roles = self.find_all()
        return [role.role_name for role in roles]


class RoleBindingRepositoryImpl(RoleBindingRepository):
    """Repository for storing and retrieving role bindings from Snowflake"""

    def __init__(self, client: SnowflakeClient) -> None:
        self.client = client
        self.table = "INTERLOCK_DB.INTERLOCK_CONTROLS.RBAC_ROLE_BINDINGS"

    def save(self, entity: RoleBindingDTO) -> RoleBindingDTO:
        """Persist role binding to Snowflake"""
        try:
            binding_id = f"{entity.role_name}:{entity.grantee_name}"
            sql = f"""
            MERGE INTO {self.table} t
            USING (SELECT
                '{binding_id}' as BINDING_ID,
                '{entity.role_name}' as ROLE_ID,
                '{entity.grantee_name}' as USER_NAME,
                {f"'{entity.binding_reason}'" if entity.binding_reason else 'NULL'} as BINDING_REASON,
                {f"'{entity.expiration_date}'" if entity.expiration_date else 'NULL'} as EXPIRATION_DATE,
                TRUE as IS_ACTIVE
            ) s
            ON t.BINDING_ID = s.BINDING_ID
            WHEN MATCHED THEN UPDATE SET
                BINDING_REASON = s.BINDING_REASON,
                EXPIRATION_DATE = s.EXPIRATION_DATE
            WHEN NOT MATCHED THEN INSERT
                (BINDING_ID, ROLE_ID, USER_NAME, BINDING_REASON, EXPIRATION_DATE, IS_ACTIVE)
                VALUES (s.BINDING_ID, s.ROLE_ID, s.USER_NAME, s.BINDING_REASON, s.EXPIRATION_DATE, s.IS_ACTIVE)
            """
            self.client.execute(sql)
            return entity
        except Exception as e:
            logger.error(f"Failed to save binding {entity.role_name}:{entity.grantee_name}: {str(e)}")
            raise

    def find_all(self) -> List[RoleBindingDTO]:
        """Get all role bindings"""
        try:
            sql = f"SELECT ROLE_ID, USER_NAME, BINDING_REASON, EXPIRATION_DATE FROM {self.table} WHERE IS_ACTIVE = TRUE"
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Query error: {error}")
                return []

            bindings = []
            if cursor:
                rows = cursor.fetchall()
                for row in rows:
                    bindings.append(RoleBindingDTO(
                        role_name=str(row.get('ROLE_ID') or ''),
                        grantee_name=str(row.get('USER_NAME') or ''),
                        grantee_type='USER',
                        binding_reason=str(row.get('BINDING_REASON')) if row.get('BINDING_REASON') else None,
                        expiration_date=str(row.get('EXPIRATION_DATE')) if row.get('EXPIRATION_DATE') else None,
                    ))
            return bindings
        except Exception as e:
            logger.error(f"Failed to fetch bindings: {str(e)}", exc_info=True)
            return []

    def find_by_role(self, role_name: str) -> List[RoleBindingDTO]:
        """Find all bindings for a role"""
        try:
            sql = f"SELECT ROLE_ID, USER_NAME, BINDING_REASON, EXPIRATION_DATE FROM {self.table} WHERE ROLE_ID = '{role_name}' AND IS_ACTIVE = TRUE"
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Query error: {error}")
                return []

            bindings = []
            if cursor:
                rows = cursor.fetchall()
                for row in rows:
                    bindings.append(RoleBindingDTO(
                        role_name=str(row.get('ROLE_ID') or ''),
                        grantee_name=str(row.get('USER_NAME') or ''),
                        grantee_type='USER',
                        binding_reason=str(row.get('BINDING_REASON')) if row.get('BINDING_REASON') else None,
                        expiration_date=str(row.get('EXPIRATION_DATE')) if row.get('EXPIRATION_DATE') else None,
                    ))
            return bindings
        except Exception as e:
            logger.error(f"Failed to find bindings for role {role_name}: {str(e)}", exc_info=True)
            return []

    def find_by_grantee(self, grantee_name: str) -> List[RoleBindingDTO]:
        """Find all roles assigned to a grantee"""
        try:
            sql = f"SELECT ROLE_ID, USER_NAME, BINDING_REASON, EXPIRATION_DATE FROM {self.table} WHERE USER_NAME = '{grantee_name}' AND IS_ACTIVE = TRUE"
            cursor, error = self.client.execute(sql)

            if error:
                logger.error(f"Query error: {error}")
                return []

            bindings = []
            if cursor:
                rows = cursor.fetchall()
                for row in rows:
                    bindings.append(RoleBindingDTO(
                        role_name=str(row.get('ROLE_ID') or ''),
                        grantee_name=str(row.get('USER_NAME') or ''),
                        grantee_type='USER',
                        binding_reason=str(row.get('BINDING_REASON')) if row.get('BINDING_REASON') else None,
                        expiration_date=str(row.get('EXPIRATION_DATE')) if row.get('EXPIRATION_DATE') else None,
                    ))
            return bindings
        except Exception as e:
            logger.error(f"Failed to find bindings for grantee {grantee_name}: {str(e)}", exc_info=True)
            return []

    def delete(self, entity_id: str) -> bool:
        """Delete binding by composite ID"""
        try:
            sql = f"DELETE FROM {self.table} WHERE BINDING_ID = '{entity_id}'"
            self.client.execute(sql)
            return True
        except Exception as e:
            logger.error(f"Failed to delete binding {entity_id}: {str(e)}")
            return False

    def delete_binding(self, role_name: str, grantee_name: str) -> bool:
        """Delete specific binding by role and grantee name"""
        binding_id = f"{role_name}:{grantee_name}"
        return self.delete(binding_id)
