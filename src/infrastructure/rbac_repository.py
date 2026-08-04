"""RBAC Repository - Role and binding persistence via the control layer"""

from typing import Any, List, Mapping, Optional
import logging
from src.domain.rbac.contracts import RoleRepository, RoleBindingRepository, RoleDefinitionDTO, RoleBindingDTO
from src.infrastructure.ports.database_client import DatabaseClientProtocol
from src.infrastructure.ports.sql_dialect import SqlDialectProtocol
from src.infrastructure.persistence.control_schema import ControlSchema
from src.infrastructure.sql_dialect_factory import SqlDialectFactory

logger = logging.getLogger(__name__)


class RoleRepositoryImpl(RoleRepository):
    """Repository for storing and retrieving role definitions"""

    COLUMNS = ("ROLE_NAME", "ROLE_SCOPE", "PARENT_ROLE", "BUSINESS_OWNER", "IS_ENABLED")

    def __init__(
        self,
        client: DatabaseClientProtocol,
        control_schema: Optional[ControlSchema] = None,
        dialect: Optional[SqlDialectProtocol] = None,
    ) -> None:
        self.client = client
        self.control_schema = control_schema or ControlSchema.from_env()
        self.dialect = dialect or SqlDialectFactory.create()
        self.table = self.control_schema.table("RBAC_ROLE_DEFINITIONS")

    @staticmethod
    def _role_from_row(row: Any) -> RoleDefinitionDTO:
        """Convert a cursor row into a RoleDefinitionDTO."""
        return RoleDefinitionDTO(
            role_name=str(row.get('ROLE_NAME') or ''),
            role_scope=str(row.get('ROLE_SCOPE') or ''),
            parent_role_name=str(row['PARENT_ROLE']) if row.get('PARENT_ROLE') else None,
            business_owner=str(row['BUSINESS_OWNER']) if row.get('BUSINESS_OWNER') else None,
            is_enabled=bool(row.get('IS_ENABLED', True)),
        )

    def _query_roles(self, where: Optional[Mapping[str, Any]], context: str) -> List[RoleDefinitionDTO]:
        """Run a filtered read and convert every row, skipping unparseable ones."""
        try:
            sql, params = self.dialect.select_rows(
                self.table, columns=self.COLUMNS, where=where, order_by="ROLE_NAME"
            )
            # Cached to reduce query frequency during UI interaction
            cursor, error = self.client.execute(sql, params, use_cache=True)

            if error:
                logger.error(f"Query error ({context}): {error}")
                return []

            roles: List[RoleDefinitionDTO] = []
            if cursor:
                for row in cursor.fetchall():
                    try:
                        roles.append(self._role_from_row(row))
                    except Exception as row_error:
                        logger.error(f"Error parsing role row: {row_error}")
            logger.debug(f"[{context}] returned {len(roles)} roles")
            return roles
        except Exception as e:
            logger.error(f"Failed to fetch roles ({context}): {str(e)}", exc_info=True)
            return []

    def save(self, entity: RoleDefinitionDTO) -> RoleDefinitionDTO:
        """Persist role"""
        try:
            logger.info(f"Saving role {entity.role_name} to {self.table}")
            sql, params = self.dialect.upsert_row(
                self.table,
                key_columns=("ROLE_ID",),
                values={
                    "ROLE_ID": entity.role_name,
                    "ROLE_NAME": entity.role_name,
                    "ROLE_TYPE": "CUSTOM",
                    "ROLE_SCOPE": entity.role_scope,
                    "PARENT_ROLE": entity.parent_role_name,
                    "BUSINESS_OWNER": entity.business_owner,
                    "IS_ENABLED": entity.is_enabled,
                },
                # ROLE_NAME and ROLE_TYPE are set at creation and never rewritten
                immutable_columns=("ROLE_NAME", "ROLE_TYPE"),
                touch_updated_at=True,
            )
            _, error = self.client.execute(sql, params)

            if error:
                logger.error(f"Failed to save role {entity.role_name}: {error}")
                raise Exception(f"Database error: {error}")

            logger.info(f"Successfully saved role {entity.role_name}")
            return entity
        except Exception as e:
            logger.error(f"Failed to save role {entity.role_name}: {str(e)}", exc_info=True)
            raise

    def find_all(self) -> List[RoleDefinitionDTO]:
        """Get all roles"""
        return self._query_roles(None, "find_all")

    def find_by_name(self, role_name: str) -> Optional[RoleDefinitionDTO]:
        """Find role by name"""
        roles = self._query_roles({"ROLE_NAME": role_name}, f"find_by_name={role_name}")
        return roles[0] if roles else None

    def delete(self, entity_id: str) -> bool:
        """Delete role by name"""
        try:
            sql, params = self.dialect.delete_rows(self.table, {"ROLE_NAME": entity_id})
            _, error = self.client.execute(sql, params)
            if error:
                logger.error(f"Failed to delete role {entity_id}: {error}")
                return False
            return True
        except Exception as e:
            logger.error(f"Failed to delete role {entity_id}: {str(e)}")
            return False

    def find_all_names(self) -> List[str]:
        """Get all role names"""
        return [role.role_name for role in self.find_all()]


class RoleBindingRepositoryImpl(RoleBindingRepository):
    """Repository for storing and retrieving role bindings"""

    COLUMNS = ("ROLE_ID", "USER_NAME", "BINDING_REASON", "EXPIRATION_DATE")

    def __init__(
        self,
        client: DatabaseClientProtocol,
        control_schema: Optional[ControlSchema] = None,
        dialect: Optional[SqlDialectProtocol] = None,
    ) -> None:
        self.client = client
        self.control_schema = control_schema or ControlSchema.from_env()
        self.dialect = dialect or SqlDialectFactory.create()
        self.table = self.control_schema.table("RBAC_ROLE_BINDINGS")

    @staticmethod
    def _binding_id(role_name: str, grantee_name: str) -> str:
        return f"{role_name}:{grantee_name}"

    @staticmethod
    def _binding_from_row(row: Any) -> RoleBindingDTO:
        """Convert a cursor row into a RoleBindingDTO."""
        return RoleBindingDTO(
            role_name=str(row.get('ROLE_ID') or ''),
            grantee_name=str(row.get('USER_NAME') or ''),
            grantee_type='USER',
            binding_reason=str(row['BINDING_REASON']) if row.get('BINDING_REASON') else None,
            expiration_date=str(row['EXPIRATION_DATE']) if row.get('EXPIRATION_DATE') else None,
        )

    def _query_bindings(self, where: Mapping[str, Any], context: str) -> List[RoleBindingDTO]:
        """Run a filtered read over active bindings."""
        try:
            sql, params = self.dialect.select_rows(self.table, columns=self.COLUMNS, where=where)
            cursor, error = self.client.execute(sql, params)

            if error:
                logger.error(f"Query error ({context}): {error}")
                return []

            bindings: List[RoleBindingDTO] = []
            if cursor:
                for row in cursor.fetchall():
                    try:
                        bindings.append(self._binding_from_row(row))
                    except Exception as row_error:
                        logger.error(f"Error parsing binding row: {row_error}")
            return bindings
        except Exception as e:
            logger.error(f"Failed to fetch bindings ({context}): {str(e)}", exc_info=True)
            return []

    def save(self, entity: RoleBindingDTO) -> RoleBindingDTO:
        """Persist role binding"""
        try:
            sql, params = self.dialect.upsert_row(
                self.table,
                key_columns=("BINDING_ID",),
                values={
                    "BINDING_ID": self._binding_id(entity.role_name, entity.grantee_name),
                    "ROLE_ID": entity.role_name,
                    "USER_NAME": entity.grantee_name,
                    "BINDING_REASON": entity.binding_reason,
                    "EXPIRATION_DATE": entity.expiration_date,
                    "IS_ACTIVE": True,
                },
                # Identity and activation state are not rewritten on re-grant
                immutable_columns=("ROLE_ID", "USER_NAME", "IS_ACTIVE"),
            )
            _, error = self.client.execute(sql, params)
            if error:
                logger.error(f"Failed to save binding {entity.role_name}:{entity.grantee_name}: {error}")
                raise Exception(f"Database error: {error}")
            return entity
        except Exception as e:
            logger.error(f"Failed to save binding {entity.role_name}:{entity.grantee_name}: {str(e)}")
            raise

    def find_all(self) -> List[RoleBindingDTO]:
        """Get all active role bindings"""
        return self._query_bindings({"IS_ACTIVE": True}, "find_all")

    def find_by_role(self, role_name: str) -> List[RoleBindingDTO]:
        """Find all active bindings for a role"""
        return self._query_bindings(
            {"ROLE_ID": role_name, "IS_ACTIVE": True}, f"find_by_role={role_name}"
        )

    def find_by_grantee(self, grantee_name: str) -> List[RoleBindingDTO]:
        """Find all active roles assigned to a grantee"""
        return self._query_bindings(
            {"USER_NAME": grantee_name, "IS_ACTIVE": True}, f"find_by_grantee={grantee_name}"
        )

    def delete(self, entity_id: str) -> bool:
        """Delete binding by composite ID"""
        try:
            sql, params = self.dialect.delete_rows(self.table, {"BINDING_ID": entity_id})
            _, error = self.client.execute(sql, params)
            if error:
                logger.error(f"Failed to delete binding {entity_id}: {error}")
                return False
            return True
        except Exception as e:
            logger.error(f"Failed to delete binding {entity_id}: {str(e)}")
            return False

    def delete_binding(self, role_name: str, grantee_name: str) -> bool:
        """Delete specific binding by role and grantee name"""
        return self.delete(self._binding_id(role_name, grantee_name))
