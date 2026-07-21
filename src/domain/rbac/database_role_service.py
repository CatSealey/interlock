"""Database Role Governance Service - Logic for DDL generation and deployment"""

import logging
from typing import List, Dict, Optional
from src.domain.rbac.contracts import DatabaseRoleService, GovernanceRepository
from src.domain.rbac.governance_models import GovLayer
from src.domain.rbac.standard_model import get_standard_model

logger = logging.getLogger(__name__)

class DatabaseRoleServiceImpl(DatabaseRoleService):
    """
    Implementation of DatabaseRoleService.
    Calculates DDL plans based on control table metadata.
    """

    def __init__(self, repository: GovernanceRepository):
        self.repo = repository

    def calculate_deployment_plan(self, database_name: str) -> List[str]:
        """Compute the set of DDL statements for a specific database"""
        try:
            ddl_statements = []

            # Use standardized model
            model = self.get_standardized_model()
            db_levels = model['database_roles']
            schema_levels = model['schema_roles']

            # 1. Create Database Roles
            for level in db_levels:
                role_name = f"{database_name}__DB_{level}"
                ddl_statements.append(f"CREATE DATABASE ROLE IF NOT EXISTS {database_name}.{role_name};")

            # 2. Create Schema Roles
            for level in schema_levels:
                role_name = f"{database_name}__SCH_{level}"
                ddl_statements.append(f"CREATE DATABASE ROLE IF NOT EXISTS {database_name}.{role_name};")

            # 3. Assign Database-level hierarchy (Database Role to Database Role)
            for child, parent in model['database_grants']:
                child_role = f"{database_name}.{database_name}__DB_{child}"
                parent_role = f"{database_name}.{database_name}__DB_{parent}"
                ddl_statements.append(f"GRANT DATABASE ROLE {child_role} TO DATABASE ROLE {parent_role};")

            # 5. Assign Schema-level hierarchy (Schema Role to Schema Role)
            for child, parent in model['schema_grants']:
                child_role = f"{database_name}.{database_name}__SCH_{child}"
                parent_role = f"{database_name}.{database_name}__SCH_{parent}"
                ddl_statements.append(f"GRANT DATABASE ROLE {child_role} TO DATABASE ROLE {parent_role};")

            return ddl_statements

        except Exception as e:
            logger.error(f"Failed to calculate deployment plan: {str(e)}")
            return []

    def deploy_database_governance(self, database_name: str) -> bool:
        """Execute the deployment plan for a specific database"""
        try:
            plan = self.calculate_deployment_plan(database_name)
            if not plan:
                logger.warning(f"No deployment plan generated for {database_name}")
                return False

            client = getattr(self.repo, 'client', None)
            if not client:
                logger.error(f"No client available for deployment")
                return False

            failed_statements = []
            for i, sql in enumerate(plan):
                _, err = client.execute(sql)
                if err:
                    logger.error(f"Statement {i} failed: {sql}")
                    logger.error(f"Error: {err}")
                    failed_statements.append((sql, err))

            if failed_statements:
                logger.warning(f"Deployment completed with {len(failed_statements)} statement(s) failing")
                return False

            return True
        except Exception as e:
            logger.error(f"Failed to deploy database governance: {str(e)}")
            return False

    def get_actual_snowflake_roles(self) -> List[str]:
        """Fetch all account roles currently in Snowflake"""
        client = getattr(self.repo, 'client', None)
        if not client:
            return []
        try:
            results = client.execute("SHOW ROLES")
            return [r[1] for r in results]
        except Exception:
            return []

    def get_actual_role_hierarchy(self) -> Dict[str, List[str]]:
        """Fetch current PARENT -> [CHILDREN] hierarchy from Snowflake"""
        # This is a complex query handled in the primary executor
        # We redirect to the executor instance if needed, or return empty
        return {}

    def get_standardized_model(self) -> Dict:
        """Return the standardized RBAC model from control tables.
        Falls back to hard-coded defaults if control tables are not available.
        """
        try:
            # Fetch from control tables
            roles_config = self.repo.get_standardized_roles_config()
            grants_config = self.repo.get_standardized_grants_config()

            if not roles_config or not grants_config:
                return self._get_default_model()

            # Build model from config
            database_roles = []
            schema_roles = []
            for role in roles_config:
                layer = role.get('LAYER') or role.get('layer')
                level = role.get('ROLE_LEVEL') or role.get('role_level')
                is_active = role.get('IS_ACTIVE') or role.get('is_active')

                if is_active and level:
                    if layer == 'DATABASE':
                        database_roles.append(level)
                    elif layer == 'SCHEMA':
                        schema_roles.append(level)

            database_grants = []
            schema_grants = []
            for grant in grants_config:
                layer = grant.get('LAYER') or grant.get('layer')
                child = grant.get('CHILD_LEVEL') or grant.get('child_level')
                parent = grant.get('PARENT_LEVEL') or grant.get('parent_level')
                is_active = grant.get('IS_ACTIVE') or grant.get('is_active')

                if is_active and child and parent:
                    if layer == 'DATABASE':
                        database_grants.append((child, parent))
                    elif layer == 'SCHEMA':
                        schema_grants.append((child, parent))

            return {
                'database_roles': database_roles,
                'schema_roles': schema_roles,
                'database_grants': database_grants,
                'schema_grants': schema_grants
            }
        except Exception as e:
            logger.error(f"Error loading standardized model from control tables: {str(e)}")
            return self._get_default_model()

    def _get_default_model(self) -> Dict:
        """Default standardized RBAC model (fallback) - uses the standard model definition"""
        return get_standard_model()

    def get_database_role_status(self, database_name: str) -> Optional[Dict]:
        """Get comprehensive status of a database's roles and grants vs standardized model"""
        try:
            client = getattr(self.repo, 'client', None)
            if not client:
                return None

            # Check if database exists
            cursor, err = client.execute(f"SHOW DATABASES LIKE '{database_name}'")
            if err or not cursor or not cursor.fetchone():
                return {'status': 'dropped', 'database_name': database_name}

            # Get standardized model
            model = self.get_standardized_model()

            # Get actual roles in database
            cursor, err = client.execute(f"SHOW DATABASE ROLES IN {database_name}")
            if err or not cursor:
                return None

            actual_roles = set()
            for row in cursor.fetchall():
                role_name = row.get('name') or row.get('NAME')
                if role_name:
                    actual_roles.add(role_name.lower())

            db_roles_exist = {}
            for role in model['database_roles']:
                role_full = f"{database_name}__db_{role}".lower()
                db_roles_exist[role] = role_full in actual_roles

            schema_roles_exist = {}
            for role in model['schema_roles']:
                role_full = f"{database_name}__sch_{role}".lower()
                schema_roles_exist[role] = role_full in actual_roles

            # Get actual grants
            actual_grants = set()
            for role_name in actual_roles:
                cursor, err = client.execute(f"SHOW GRANTS ON DATABASE ROLE {database_name}.{role_name}")
                if not err and cursor:
                    for row in cursor.fetchall():
                        # SHOW GRANTS returns: name (what was granted), grantee_name (what received it), granted_to (type of recipient)
                        granted_role_name = row.get('name') or row.get('NAME') or ''
                        grantee = row.get('grantee_name') or row.get('GRANTEE_NAME') or ''
                        granted_to = row.get('granted_to') or row.get('GRANTED_TO') or ''

                        # We only care about DATABASE ROLE grants (where granted_to = DATABASE_ROLE)
                        if granted_to == 'DATABASE_ROLE' and granted_role_name and grantee:
                            granted_role = granted_role_name.split('.')[-1].lower()
                            grantee_role = grantee.split('.')[-1].lower() if '.' in grantee else grantee.lower()
                            # Store as (parent, child) - parent received the child role
                            actual_grants.add((grantee_role, granted_role))
                            logger.info(f"Found grant: {grantee_role} -> {granted_role}")

            # Check which grants exist
            db_grants_exist = {}
            for child, parent in model['database_grants']:
                child_full = f"{database_name}__db_{child}".lower()
                parent_full = f"{database_name}__db_{parent}".lower()
                # Check if the grant tuple (parent, child) exists
                db_grants_exist[f"{child}→{parent}"] = (parent_full, child_full) in actual_grants

            schema_grants_exist = {}
            for child, parent in model['schema_grants']:
                child_full = f"{database_name}__sch_{child}".lower()
                parent_full = f"{database_name}__sch_{parent}".lower()
                # Check if the grant tuple (parent, child) exists
                schema_grants_exist[f"{child}→{parent}"] = (parent_full, child_full) in actual_grants

            # Find non-standard roles (roles that don't match the standardized pattern)
            standard_role_names = set()
            for role in model['database_roles']:
                standard_role_names.add(f"{database_name}__db_{role}".lower())
            for role in model['schema_roles']:
                standard_role_names.add(f"{database_name}__sch_{role}".lower())

            non_standard_roles = [r for r in actual_roles if r not in standard_role_names]

            # Find non-standard grants (grants that don't match the standardized hierarchy)
            expected_grants = set()
            for child, parent in model['database_grants']:
                child_full = f"{database_name}__db_{child}".lower()
                parent_full = f"{database_name}__db_{parent}".lower()
                expected_grants.add((parent_full, child_full))
            for child, parent in model['schema_grants']:
                child_full = f"{database_name}__sch_{child}".lower()
                parent_full = f"{database_name}__sch_{parent}".lower()
                expected_grants.add((parent_full, child_full))

            non_standard_grants = [g for g in actual_grants if g not in expected_grants]

            # Determine overall status
            all_db_roles = all(db_roles_exist.values())
            all_schema_roles = all(schema_roles_exist.values())
            all_db_grants = all(db_grants_exist.values())
            all_schema_grants = all(schema_grants_exist.values())
            has_non_standard = len(non_standard_roles) > 0 or len(non_standard_grants) > 0

            if all_db_roles and all_schema_roles and all_db_grants and all_schema_grants and not has_non_standard:
                status = 'ok'
            elif has_non_standard:
                status = 'non_standard'  # Has non-standard roles/grants
            elif all_db_roles and all_schema_roles:
                status = 'partial'  # Missing grants
            elif db_roles_exist.get('OWNER') or schema_roles_exist.get('OWNER'):
                status = 'partial'  # Some roles exist
            else:
                status = 'missing'  # No roles exist

            return {
                'status': status,
                'database_name': database_name,
                'db_roles_exist': db_roles_exist,
                'db_roles_count': (sum(1 for v in db_roles_exist.values() if v), len(model['database_roles'])),
                'schema_roles_exist': schema_roles_exist,
                'schema_roles_count': (sum(1 for v in schema_roles_exist.values() if v), len(model['schema_roles'])),
                'db_grants_exist': db_grants_exist,
                'schema_grants_exist': schema_grants_exist,
                'non_standard_roles': non_standard_roles,
                'non_standard_grants': non_standard_grants,
                'all_correct': all_db_roles and all_schema_roles and all_db_grants and all_schema_grants and not has_non_standard
            }

        except Exception as e:
            logger.error(f"Error getting database role status for {database_name}: {str(e)}")
            return None

    def get_non_standard_roles(self, database_name: str) -> Optional[List[str]]:
        """Get list of roles in database that are not in our standardized set"""
        try:
            role_info = self.get_database_role_counts(database_name)
            if not role_info:
                return None

            # Get client and query actual roles
            client = getattr(self.repo, 'client', None)
            if not client:
                return None

            cursor, err = client.execute(f"SHOW DATABASE ROLES IN {database_name}")
            if err or not cursor:
                return None

            actual_roles = set()
            for row in cursor.fetchall():
                role_name = row.get('name') or row.get('NAME')
                if role_name:
                    actual_roles.add(role_name.lower())

            # Get standardized role patterns
            privileges = self.repo.get_privilege_matrix()
            db_levels = sorted(list(set(p.access_level for p in privileges if p.layer == GovLayer.DATABASE)))
            schema_levels = sorted(list(set(p.access_level for p in privileges if p.layer == GovLayer.SCHEMA)))

            standard_patterns = set()
            for level in db_levels:
                standard_patterns.add(f"{database_name}__db_{level}".lower())
            for level in schema_levels:
                standard_patterns.add(f"{database_name}__sch_{level}".lower())

            # Find non-standard roles
            non_standard = [r for r in actual_roles if r not in standard_patterns]
            return non_standard if non_standard else []

        except Exception as e:
            logger.error(f"Error getting non-standard roles for {database_name}: {str(e)}")
            return None

    def verify_database_roles(self, database_name: str) -> bool:
        """Verify that all required standardized roles exist in the database"""
        result = self.get_database_role_counts(database_name)
        if not result:
            return False
        return result['db_roles_present'] == result['db_roles_expected'] and \
               result['schema_roles_present'] == result['schema_roles_expected']

    def get_database_role_counts(self, database_name: str) -> Optional[Dict]:
        """Get counts of database and schema roles present vs expected, including hierarchy verification"""
        try:
            # Get the roles that should exist
            privileges = self.repo.get_privilege_matrix()
            hierarchy = self.repo.get_access_hierarchy()

            db_levels = sorted(list(set(
                p.access_level for p in privileges if p.layer == GovLayer.DATABASE
            )))
            schema_levels = sorted(list(set(
                p.access_level for p in privileges if p.layer == GovLayer.SCHEMA
            )))

            # Get the client to query actual roles
            client = getattr(self.repo, 'client', None)
            if not client:
                logger.warning(f"No client available to verify roles for {database_name}")
                return None

            # Check if database exists first
            cursor, err = client.execute(f"SHOW DATABASES LIKE '{database_name}'")
            if err or not cursor or not cursor.fetchone():
                logger.warning(f"Database {database_name} not found")
                return None

            # Get actual database roles
            cursor, err = client.execute(f"SHOW DATABASE ROLES IN {database_name}")
            if err:
                logger.warning(f"Error querying database roles in {database_name}: {err}")
                return None

            if not cursor:
                return None

            actual_roles = set()
            for row in cursor.fetchall():
                role_name = row.get('name') or row.get('NAME')
                if role_name:
                    actual_roles.add(role_name.lower())

            # Count database roles
            db_roles_present = 0
            for level in db_levels:
                expected_role = f"{database_name}__db_{level}".lower()
                if expected_role in actual_roles:
                    db_roles_present += 1

            # Count schema roles
            schema_roles_present = 0
            for level in schema_levels:
                expected_role = f"{database_name}__sch_{level}".lower()
                if expected_role in actual_roles:
                    schema_roles_present += 1

            # Check hierarchy grants
            grants_correct = self._verify_role_hierarchy(database_name, hierarchy)

            return {
                'db_roles_present': db_roles_present,
                'db_roles_expected': len(db_levels),
                'schema_roles_present': schema_roles_present,
                'schema_roles_expected': len(schema_levels),
                'all_present': db_roles_present == len(db_levels) and schema_roles_present == len(schema_levels),
                'hierarchy_correct': grants_correct
            }

        except Exception as e:
            logger.error(f"Error getting role counts for {database_name}: {str(e)}")
            return None

    def _verify_role_hierarchy(self, database_name: str, hierarchy) -> bool:
        """Verify that role hierarchy grants are correctly established"""
        try:
            client = getattr(self.repo, 'client', None)
            if not client:
                return False

            # Get all roles in the database to check grants for each
            cursor, err = client.execute(f"SHOW DATABASE ROLES IN {database_name}")
            if err or not cursor:
                logger.warning(f"Could not get roles for {database_name}: {err}")
                return False

            roles_list = []
            for row in cursor.fetchall():
                role_name = row.get('name') or row.get('NAME')
                if role_name:
                    roles_list.append(role_name)

            # Collect all actual grants
            actual_grants = set()
            for role in roles_list:
                cursor, err = client.execute(f"SHOW GRANTS ON DATABASE ROLE {database_name}.{role}")
                if err:
                    logger.warning(f"Could not verify grants for role {role}: {err}")
                    continue

                if cursor:
                    for row in cursor.fetchall():
                        # SHOW GRANTS ON DATABASE ROLE returns columns like GRANTED_ON, GRANTEE_NAME, GRANT_NAME
                        grantee = row.get('GRANTEE_NAME') or row.get('grantee_name') or ''
                        granted_role = row.get('GRANT_NAME') or row.get('grant_name') or ''
                        granted_on = row.get('GRANTED_ON') or row.get('granted_on') or ''

                        # We only care about DATABASE ROLE grants (not privilege grants)
                        if granted_on == 'DATABASE ROLE' and granted_role and grantee:
                            actual_grants.add((grantee.lower(), granted_role.lower()))

            # Check expected hierarchy grants
            for node in hierarchy:
                # Get layer names (handle both enum and string types)
                layer_value = node.layer.value if hasattr(node.layer, 'value') else str(node.layer)
                parent_layer_value = node.parent_layer.value if hasattr(node.parent_layer, 'value') else str(node.parent_layer)

                if parent_layer_value == layer_value:  # Only check same-layer hierarchy
                    # Use abbreviated layer name (DB for DATABASE, SCH for SCHEMA) to match deployment naming
                    layer_abbr = "DB" if layer_value.upper() == "DATABASE" else "SCH"
                    child_role = f"{database_name}__{layer_abbr}_{node.access_level}".lower()
                    parent_role = f"{database_name}__{layer_abbr}_{node.parent_access_level}".lower()

                    # Check if this grant exists (parent grants child role to itself)
                    grant_found = (parent_role, child_role) in actual_grants

                    if not grant_found:
                        logger.warning(f"Missing grant: {child_role} granted to {parent_role}")
                        return False

            return True

        except Exception as e:
            logger.error(f"Error verifying role hierarchy for {database_name}: {str(e)}")
            return False
