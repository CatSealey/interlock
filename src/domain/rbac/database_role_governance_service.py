"""Database Role Governance Service - CRUD operations for database roles"""

import logging
from typing import List, Optional, Dict, Any
from src.domain.rbac.contracts import GovernanceRepository
from src.domain.core.contracts import Result
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class DatabaseRoleGovernanceService:
    """
    Service for database role governance CRUD operations.

    Single Responsibility: Manage database role definitions with proper
    validation and audit trail following SRP principles.
    """

    def __init__(self, governance_repository: GovernanceRepository) -> None:
        """
        Initialize with dependency injection.

        Args:
            governance_repository: Repository for database role governance data
        """
        self.repo = governance_repository

    # ============================================================================
    # MANAGED DATABASES
    # ============================================================================

    def get_managed_databases(self) -> Result[List[Dict[str, Any]]]:
        """
        Retrieve all databases currently under governance management.

        Returns:
            Result with list of managed databases or errors
        """
        try:
            managed_dbs = self.repo.get_managed_databases()
            return Result.ok([
                {
                    "database_name": db.database_name,
                    "is_managed": db.is_managed,
                    "is_imported_share": db.is_imported_share,
                }
                for db in managed_dbs
            ])
        except AppError as e:
            error_msg = f"Failed to fetch managed databases: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    def get_unmanaged_databases(self) -> Result[List[str]]:
        """
        Retrieve all standard databases not yet under governance.

        Returns:
            Result with list of unmanaged database names or errors
        """
        try:
            unmanaged_dbs = self.repo.get_unmanaged_databases()
            return Result.ok(unmanaged_dbs)
        except AppError as e:
            error_msg = f"Failed to fetch unmanaged databases: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    def get_schemas(self, database_name: str) -> Result[List[str]]:
        """
        Retrieve schemas within a database.

        Args:
            database_name: Name of the database

        Returns:
            Result with list of schema names or errors
        """
        try:
            return Result.ok(self.repo.list_schemas(database_name))
        except AppError as e:
            error_msg = f"Failed to fetch schemas for {database_name}: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    def get_tables(self, database_name: str, schema_name: str) -> Result[List[str]]:
        """
        Retrieve tables within a database schema.

        Args:
            database_name: Name of the database
            schema_name: Name of the schema

        Returns:
            Result with list of table names or errors
        """
        try:
            return Result.ok(self.repo.list_tables(database_name, schema_name))
        except AppError as e:
            error_msg = f"Failed to fetch tables for {database_name}.{schema_name}: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    def get_columns(
        self, database_name: str, schema_name: str, table_name: str,
    ) -> Result[List[str]]:
        """
        Retrieve columns within a table.

        Args:
            database_name: Name of the database
            schema_name: Name of the schema
            table_name: Name of the table

        Returns:
            Result with list of column names or errors
        """
        try:
            return Result.ok(self.repo.list_columns(database_name, schema_name, table_name))
        except AppError as e:
            error_msg = (
                f"Failed to fetch columns for {database_name}.{schema_name}.{table_name}: "
                f"{str(e)}"
            )
            logger.error(error_msg)
            return Result.fail([error_msg])

    def update_managed_database(
        self,
        database_name: str,
        is_managed: bool,
    ) -> Result[Dict[str, Any]]:
        """
        Add or remove a database from governance management.

        Args:
            database_name: Name of the database
            is_managed: True to add to management, False to remove

        Returns:
            Result with operation details or errors
        """
        try:
            # Validate database name
            if not database_name or not isinstance(database_name, str):
                return Result.fail(["Invalid database name"])

            success = self.repo.update_managed_database(database_name, is_managed)

            if not success:
                error_msg = f"Failed to update management status for {database_name}"
                logger.error(error_msg)
                return Result.fail([error_msg])

            action = "added to" if is_managed else "removed from"
            logger.info('Database %s %s governance management', database_name, action)

            return Result.ok({
                "database_name": database_name,
                "is_managed": is_managed,
                "action": "ADD" if is_managed else "REMOVE",
            })
        except AppError as e:
            error_msg = f"Failed to update database management: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    # ============================================================================
    # DATABASE ROLES - STANDARDIZED ROLES
    # ============================================================================

    def create_database_role(
        self,
        role_id: str,
        layer: str,
        role_level: str,
        description: Optional[str] = None,
        reason: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """
        Create a new standardized database role.

        Args:
            role_id: Unique identifier for the role
            layer: "DATABASE" or "SCHEMA"
            role_level: Access level (OWNER, WRITER, READER, etc.)
            description: Human-readable description
            reason: Reason for creation (audit trail)

        Returns:
            Result with created role details or errors
        """
        try:
            # Validate inputs
            errors = self._validate_role_creation(role_id, layer, role_level)
            if errors:
                return Result.fail(errors)

            success = self.repo.save_standardized_role(
                role_id=role_id,
                layer=layer,
                role_level=role_level,
                description=description,
                is_active=True,
                reason=reason,
            )

            if not success:
                return Result.fail([f"Failed to create role {role_id}"])

            logger.info('Created database role: %s (%s/%s)', role_id, layer, role_level)

            return Result.ok({
                "role_id": role_id,
                "layer": layer,
                "role_level": role_level,
                "description": description,
                "is_active": True,
            })
        except AppError as e:
            error_msg = f"Failed to create database role: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    def get_database_roles(
        self,
        layer: Optional[str] = None,
    ) -> Result[List[Dict[str, Any]]]:
        """
        Retrieve standardized database roles with optional filtering.

        Args:
            layer: Optional filter by "DATABASE" or "SCHEMA"

        Returns:
            Result with list of roles or errors
        """
        try:
            all_roles = self.repo.get_standardized_roles_config()

            # Filter by layer if specified
            if layer:
                filtered_roles = [r for r in all_roles if r.get("LAYER") == layer]
            else:
                filtered_roles = all_roles

            return Result.ok(filtered_roles)
        except AppError as e:
            error_msg = f"Failed to fetch database roles: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    def update_database_role(
        self,
        role_id: str,
        layer: str,
        role_level: str,
        description: Optional[str] = None,
        reason: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """
        Update an existing standardized database role.

        Args:
            role_id: Role identifier
            layer: "DATABASE" or "SCHEMA"
            role_level: Access level
            description: Updated description
            reason: Reason for update (audit trail)

        Returns:
            Result with updated role details or errors
        """
        try:
            # Validate inputs
            errors = self._validate_role_creation(role_id, layer, role_level)
            if errors:
                return Result.fail(errors)

            success = self.repo.save_standardized_role(
                role_id=role_id,
                layer=layer,
                role_level=role_level,
                description=description,
                is_active=True,
                reason=reason,
            )

            if not success:
                return Result.fail([f"Failed to update role {role_id}"])

            logger.info('Updated database role: %s', role_id)

            return Result.ok({
                "role_id": role_id,
                "layer": layer,
                "role_level": role_level,
                "description": description,
                "is_active": True,
            })
        except AppError as e:
            error_msg = f"Failed to update database role: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    def delete_database_role(
        self,
        role_id: str,
        reason: Optional[str] = None,
    ) -> Result[Dict[str, str]]:
        """
        Delete a standardized database role.

        Args:
            role_id: Role identifier
            reason: Reason for deletion (audit trail)

        Returns:
            Result with confirmation or errors
        """
        try:
            if not role_id:
                return Result.fail(["Invalid role_id"])

            success = self.repo.delete_standardized_role(role_id, reason)

            if not success:
                return Result.fail([f"Failed to delete role {role_id}"])

            logger.info('Deleted database role: %s', role_id)

            return Result.ok({"role_id": role_id, "status": "DELETED"})
        except AppError as e:
            error_msg = f"Failed to delete database role: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    # ============================================================================
    # ACCOUNT ROLE MAPPING
    # ============================================================================

    def get_account_role_mappings(self) -> Result[List[Dict[str, Any]]]:
        """
        Retrieve the account-role mappings configured for standardized role levels.

        Returns:
            Result with list of mappings or errors
        """
        try:
            return Result.ok(self.repo.get_standardized_account_role_mappings())
        except AppError as e:
            error_msg = f"Failed to fetch account role mappings: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    def create_account_role_mapping(
        self, role_id: str, account_role_name: str,
    ) -> Result[Dict[str, Any]]:
        """
        Map a standardized role level to an account role.

        Every managed database's deployed instance of role_id (e.g.
        TEST_DB__SCH_WRITER) is granted to this account role on the next
        deploy, rather than granting it database-by-database.

        Args:
            role_id: Standardized role identifier (e.g. "SCH_WRITER")
            account_role_name: Existing account role to grant it to

        Returns:
            Result with created mapping details or errors
        """
        try:
            if not role_id or not account_role_name:
                return Result.fail(["Invalid role_id or account_role_name"])

            mapping_id = self.repo.save_standardized_account_role_mapping(
                role_id, account_role_name)

            if not mapping_id:
                return Result.fail([
                    f"Failed to map {role_id} to account role {account_role_name}"])

            logger.info('Mapped role %s to account role %s', role_id, account_role_name)

            return Result.ok({
                "mapping_id": mapping_id,
                "role_id": role_id,
                "account_role_name": account_role_name,
            })
        except AppError as e:
            error_msg = f"Failed to create account role mapping: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    def delete_account_role_mapping(self, mapping_id: str) -> Result[Dict[str, str]]:
        """
        Remove a standardized role level -> account role mapping.

        Args:
            mapping_id: Mapping identifier

        Returns:
            Result with confirmation or errors
        """
        try:
            if not mapping_id:
                return Result.fail(["Invalid mapping_id"])

            success = self.repo.delete_standardized_account_role_mapping(mapping_id)

            if not success:
                return Result.fail([f"Failed to delete mapping {mapping_id}"])

            return Result.ok({"mapping_id": mapping_id, "status": "DELETED"})
        except AppError as e:
            error_msg = f"Failed to delete account role mapping: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    # ============================================================================
    # PRIVILEGE MANAGEMENT
    # ============================================================================

    def get_role_permissions(self, role_id: str) -> Result[List[Dict[str, Any]]]:
        """
        Retrieve permissions assigned to a role.

        Args:
            role_id: Role identifier

        Returns:
            Result with list of permissions or errors
        """
        try:
            if not role_id:
                return Result.fail(["Invalid role_id"])

            perms = self.repo.get_role_permissions(role_id)
            return Result.ok(perms)
        except AppError as e:
            error_msg = f"Failed to fetch role permissions: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    def add_role_permission(
        self,
        role_id: str,
        privilege: str,
        child_object_type: Optional[str] = None,
        privilege_type: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """
        Add a permission to a role.

        Args:
            role_id: Role identifier
            privilege: Privilege name (e.g., SELECT, INSERT, DELETE)
            child_object_type: Object type (e.g., TABLE, VIEW)
            privilege_type: Type of privilege (e.g., DML, DDL, GOVERNANCE)

        Returns:
            Result with confirmation or errors
        """
        try:
            # Validate inputs
            if not role_id or not privilege:
                return Result.fail(["Invalid role_id or privilege"])

            success = self.repo.save_role_permission(
                role_id=role_id,
                privilege=privilege,
                child_object_type=child_object_type,
                privilege_type=privilege_type or "GRANT",
            )

            if not success:
                return Result.fail([f"Failed to add permission to role {role_id}"])

            logger.info('Added permission %s to role %s', privilege, role_id)

            return Result.ok({
                "role_id": role_id,
                "privilege": privilege,
                "child_object_type": child_object_type,
                "privilege_type": privilege_type,
                "status": "ADDED",
            })
        except AppError as e:
            error_msg = f"Failed to add role permission: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    def get_available_privileges(
        self,
        layer: str,
        access_level: str,
    ) -> Result[List[Dict[str, Any]]]:
        """
        Retrieve available privileges for a role configuration.

        Args:
            layer: "DATABASE" or "SCHEMA"
            access_level: Access level (OWNER, WRITER, READER, etc.)

        Returns:
            Result with list of available privileges or errors
        """
        try:
            if not layer or not access_level:
                return Result.fail(["Invalid layer or access_level"])

            privileges = self.repo.get_privileges_for_level(layer, access_level)
            return Result.ok(privileges)
        except AppError as e:
            error_msg = f"Failed to fetch available privileges: {str(e)}"
            logger.error(error_msg)
            return Result.fail([error_msg])

    # ============================================================================
    # VALIDATION HELPERS
    # ============================================================================

    def _validate_role_creation(
        self,
        role_id: str,
        layer: str,
        role_level: str,
    ) -> List[str]:
        """
        Validate role creation parameters.

        Args:
            role_id: Role identifier
            layer: "DATABASE" or "SCHEMA"
            role_level: Access level

        Returns:
            List of error messages (empty if valid)
        """
        errors = []

        if not role_id or not isinstance(role_id, str):
            errors.append("Invalid role_id: must be a non-empty string")

        if layer not in ["DATABASE", "SCHEMA"]:
            errors.append("Invalid layer: must be 'DATABASE' or 'SCHEMA'")

        if not role_level or not isinstance(role_level, str):
            errors.append("Invalid role_level: must be a non-empty string")

        return errors
