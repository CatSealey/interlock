"""RLS Service - Orchestrates all RLS workflows"""

from uuid import uuid4

from src.domain.core.contracts import AuditLogger, Result
from src.domain.core.exceptions import AppError
from src.domain.rls.contracts import (
    CoverageStatsDTO,
    RLSAssignmentDTO,
    RLSAssignmentRepository,
    RLSExecutionGateway,
    RLSPolicyDTO,
    RLSPolicyRepository,
    RLSValidator,
)
from src.domain.security_governance.advanced import RLSDryRunService


class RLSService:
    """Service orchestrating RLS policy and assignment workflows"""

    def __init__(
        self,
        policy_repository: RLSPolicyRepository,
        assignment_repository: RLSAssignmentRepository,
        validator: RLSValidator,
        audit_logger: AuditLogger,
        execution_gateway: RLSExecutionGateway | None = None,
    ) -> None:
        """Initialize the component."""
        self.policy_repo = policy_repository
        self.assignment_repo = assignment_repository
        self.validator = validator
        self.audit_logger = audit_logger
        # Optional: deploys ROW_ACCESS policies to the real provider on
        # create. Without it (unsupported provider, no client configured)
        # create_policy still works, saving the governance record alone.
        self.execution_gateway = execution_gateway

    # =========================================================================
    # POLICY MANAGEMENT
    # =========================================================================

    def _deploy_row_access_policy(self, policy_dto: RLSPolicyDTO) -> str | None:
        """Create the real row access policy in the provider.

        Returns an error message on failure, or None on success/skip. Only
        attempted when there's a gateway, a database/schema to target, and at
        least one referenced column - a freeform expression with nothing in
        columns_affected has nothing typed to build an argument list from, so
        it's left as a governance record only, same as before this existed.
        """
        if (
            self.execution_gateway is None
            or not policy_dto.database_name
            or not policy_dto.schema_name
            or not policy_dto.columns_affected
        ):
            return None

        column_types = self.execution_gateway.get_column_types(
            policy_dto.database_name, policy_dto.schema_name, policy_dto.table_name)

        if not column_types:
            return (
                f"Could not read any columns for "
                f"{policy_dto.database_name}.{policy_dto.schema_name}.{policy_dto.table_name} - "
                "check the table exists and the connected role has privileges on it."
            )

        columns = []
        for column in policy_dto.columns_affected:
            data_type = column_types.get(column.upper())
            if not data_type:
                return (
                    f"Could not determine the data type for column '{column}' on "
                    f"{policy_dto.table_name} - does it exist in that table? Columns found: "
                    f"{', '.join(sorted(column_types)) or 'none'}"
                )
            columns.append((column, data_type))

        create_sql = self.execution_gateway.sql_create_row_access_policy(
            policy_dto.database_name, policy_dto.schema_name, policy_dto.policy_name,
            columns, policy_dto.expression, policy_dto.description or "",
        )
        created, create_error = self.execution_gateway.execute(create_sql)
        if not created:
            return f"Snowflake rejected the policy: {create_error}"

        # Creating the policy has no effect until it's attached to the table -
        # without this, "creating" a policy would silently filter nothing.
        already_attached = (
            policy_dto.policy_name in self.execution_gateway.get_row_access_policy_references(
                policy_dto.database_name, policy_dto.schema_name, policy_dto.table_name)
        )
        if already_attached:
            return None

        return self._attach_row_access_policy(
            self.execution_gateway, policy_dto, policy_dto.database_name, policy_dto.schema_name,
            columns,
        )

    @staticmethod
    def _attach_row_access_policy(
        gateway: RLSExecutionGateway,
        policy_dto: RLSPolicyDTO,
        database_name: str,
        schema_name: str,
        columns: list[tuple[str, str]],
    ) -> str | None:
        """Attach a created policy to its table, rolling back on failure."""
        attach_sql = gateway.sql_add_row_access_policy_to_table(
            database_name, schema_name, policy_dto.table_name,
            policy_dto.policy_name, [column for column, _ in columns],
        )
        attached, attach_error = gateway.execute(attach_sql)
        if attached:
            return None

        # Half-deployed (created but unattached) is worse than not deployed at
        # all - it looks configured but filters nothing - so roll the create back.
        drop_sql = gateway.sql_drop_row_access_policy(
            database_name, schema_name, policy_dto.policy_name)
        gateway.execute(drop_sql)
        return f"Snowflake rejected attaching the policy to {policy_dto.table_name}: {attach_error}"

    def create_policy(self, policy_dto: RLSPolicyDTO) -> Result[RLSPolicyDTO]:
        """Create new RLS policy"""
        try:
            # Validate DTO
            errors = self.validator.validate_policy(policy_dto)
            if errors:
                self.audit_logger.log_failure(
                    action="create_policy",
                    resource=policy_dto.policy_name,
                    reason=" | ".join(errors),
                )
                return Result.fail(errors)

            # Deploy to the provider first: a governance record for a policy
            # Snowflake rejected would drift from reality immediately.
            if policy_dto.policy_type == "ROW_ACCESS":
                deploy_error = self._deploy_row_access_policy(policy_dto)
                if deploy_error:
                    self.audit_logger.log_failure(
                        action="create_policy",
                        resource=policy_dto.policy_name,
                        reason=deploy_error,
                    )
                    return Result.fail([deploy_error])

            # Save
            saved = self.policy_repo.save(policy_dto)

            # Audit
            self.audit_logger.log_success(
                action="create_policy",
                resource=saved.policy_name,
                details={"message": f"Policy for {saved.table_name}"},
            )

            return Result.ok(saved)

        except AppError as e:
            self.audit_logger.log_failure(
                action="create_policy",
                resource=policy_dto.policy_name,
                reason=str(e),
            )
            return Result.fail([f"Error creating policy: {str(e)}"])

    def update_policy(self, policy_dto: RLSPolicyDTO) -> Result[RLSPolicyDTO]:
        """Update existing RLS policy"""
        try:
            errors = self.validator.validate_policy(policy_dto)
            if errors:
                self.audit_logger.log_failure(
                    action="update_policy",
                    resource=policy_dto.policy_name,
                    reason=" | ".join(errors),
                )
                return Result.fail(errors)

            saved = self.policy_repo.save(policy_dto)

            self.audit_logger.log_success(
                action="update_policy",
                resource=saved.policy_name,
                details={"message": "Policy updated"},
            )

            return Result.ok(saved)

        except AppError as e:
            self.audit_logger.log_failure(
                action="update_policy",
                resource=policy_dto.policy_name,
                reason=str(e),
            )
            return Result.fail([f"Error updating policy: {str(e)}"])

    def get_all_policies(self) -> Result[list[RLSPolicyDTO]]:
        """Get all RLS policies"""
        try:
            policies = self.policy_repo.find_all()
            return Result.ok(policies)
        except AppError as e:
            return Result.fail([f"Error retrieving policies: {str(e)}"])

    def get_policy(self, policy_name: str) -> Result[RLSPolicyDTO | None]:
        """Get policy by name"""
        try:
            policy = self.policy_repo.find_by_id(policy_name)
            return Result.ok(policy)
        except AppError as e:
            return Result.fail([f"Error retrieving policy: {str(e)}"])

    def get_policies_by_table(self, table_name: str) -> Result[list[RLSPolicyDTO]]:
        """Get all policies for a table"""
        try:
            policies = self.policy_repo.find_by_table(table_name)
            return Result.ok(policies)
        except AppError as e:
            return Result.fail([f"Error retrieving policies: {str(e)}"])

    def preview_policy(self, policy_name: str, limit: int = 50) -> Result[dict]:
        """Sample real rows from the policy's table and show which stay visible under it.

        Requires a real ROW_ACCESS policy with database/schema/table
        coordinates and an execution gateway that can query the provider -
        a governance-record-only policy (no gateway, or created before
        database/schema tracking existed) has nothing real to sample.
        """
        policy = self.policy_repo.find_by_id(policy_name)
        if not policy:
            return Result.fail([f"Policy '{policy_name}' not found"])
        if policy.policy_type != "ROW_ACCESS":
            return Result.fail(["Only row access policies can be previewed against real data"])
        if not policy.database_name or not policy.schema_name:
            return Result.fail([
                "This policy has no database/schema recorded, so its table can't be sampled",
            ])
        if self.execution_gateway is None:
            return Result.fail(["Previewing real data isn't supported for this provider"])

        sample = self.execution_gateway.sample_rows(
            policy.database_name, policy.schema_name, policy.table_name, limit)
        dry_run = RLSDryRunService()
        visible_rows, diff = dry_run.evaluate(sample, policy.expression, {})
        return Result.ok({
            "sample_rows": sample,
            "visible_rows": visible_rows,
            "diff": diff.__dict__,
            "expression_supported": dry_run.is_expression_supported(policy.expression),
        })

    def delete_policy(self, policy_name: str) -> Result[None]:
        """Delete policy"""
        try:
            deleted = self.policy_repo.delete(policy_name)
            if deleted:
                self.audit_logger.log_success(
                    action="delete_policy",
                    resource=policy_name,
                    details={"message": "Policy deleted"},
                )
                return Result.ok(None)
            else:
                return Result.fail([f"Policy '{policy_name}' not found"])
        except AppError as e:
            self.audit_logger.log_failure(
                action="delete_policy",
                resource=policy_name,
                reason=str(e),
            )
            return Result.fail([f"Error deleting policy: {str(e)}"])

    # =========================================================================
    # ASSIGNMENT MANAGEMENT
    # =========================================================================

    def assign_policy(self, assignment_dto: RLSAssignmentDTO) -> Result[RLSAssignmentDTO]:
        """Assign policy to user/role"""
        try:
            # Generate ID if not provided
            assignment_id = assignment_dto.assignment_id or str(uuid4())

            # Carry the generated ID onto the DTO, then validate that DTO.
            # RLSValidator.validate_assignment requires an RLSAssignmentDTO, so
            # validating an intermediate domain model — which was built here,
            # checked, and then discarded — rejected every assignment.
            saved_dto = RLSAssignmentDTO(
                assignment_id=assignment_id,
                policy_name=assignment_dto.policy_name,
                grantee_type=assignment_dto.grantee_type,
                grantee_name=assignment_dto.grantee_name,
                assignment_reason=assignment_dto.assignment_reason,
                is_exception=assignment_dto.is_exception,
                approved_by=assignment_dto.approved_by,
            )

            errors = self.validator.validate_assignment(saved_dto)
            if errors:
                self.audit_logger.log_failure(
                    action="assign_policy",
                    resource=f"{saved_dto.policy_name}→{saved_dto.grantee_name}",
                    reason=" | ".join(errors),
                )
                return Result.fail(errors)

            # A policy must exist before it can be assigned, otherwise the
            # control layer accumulates assignments that reference nothing.
            if self.policy_repo.find_by_id(saved_dto.policy_name) is None:
                reason = f"Policy '{saved_dto.policy_name}' not found"
                self.audit_logger.log_failure(
                    action="assign_policy",
                    resource=f"{saved_dto.policy_name}→{saved_dto.grantee_name}",
                    reason=reason,
                )
                return Result.fail([reason])

            saved = self.assignment_repo.save(saved_dto)

            self.audit_logger.log_success(
                action="assign_policy",
                resource=f"{saved.policy_name}→{saved.grantee_name}",
                details={"message": f"Assigned to {saved.grantee_type}"},
            )

            return Result.ok(saved)

        except AppError as e:
            self.audit_logger.log_failure(
                action="assign_policy",
                resource=f"{assignment_dto.policy_name}→{assignment_dto.grantee_name}",
                reason=str(e),
            )
            return Result.fail([f"Error assigning policy: {str(e)}"])

    def get_all_assignments(self) -> Result[list[RLSAssignmentDTO]]:
        """Get all assignments"""
        try:
            assignments = self.assignment_repo.find_all()
            return Result.ok(assignments)
        except AppError as e:
            return Result.fail([f"Error retrieving assignments: {str(e)}"])

    def get_assignments_by_policy(
        self, policy_name: str
    ) -> Result[list[RLSAssignmentDTO]]:
        """Get all assignments for a policy"""
        try:
            assignments = self.assignment_repo.find_by_policy(policy_name)
            return Result.ok(assignments)
        except AppError as e:
            return Result.fail([f"Error retrieving assignments: {str(e)}"])

    def get_assignments_by_grantee(
        self, grantee_name: str
    ) -> Result[list[RLSAssignmentDTO]]:
        """Get all assignments for a grantee"""
        try:
            assignments = self.assignment_repo.find_by_grantee(grantee_name)
            return Result.ok(assignments)
        except AppError as e:
            return Result.fail([f"Error retrieving assignments: {str(e)}"])

    def revoke_assignment(self, assignment_id: str) -> Result[None]:
        """Revoke policy assignment"""
        try:
            deleted = self.assignment_repo.delete(assignment_id)
            if deleted:
                self.audit_logger.log_success(
                    action="revoke_assignment",
                    resource=assignment_id,
                    details={"message": "Assignment revoked"},
                )
                return Result.ok(None)
            else:
                return Result.fail([f"Assignment '{assignment_id}' not found"])
        except AppError as e:
            self.audit_logger.log_failure(
                action="revoke_assignment",
                resource=assignment_id,
                reason=str(e),
            )
            return Result.fail([f"Error revoking assignment: {str(e)}"])

    # =========================================================================
    # COVERAGE ANALYTICS
    # =========================================================================

    def get_coverage_stats(self) -> Result[CoverageStatsDTO]:
        """Calculate RLS coverage statistics across all policies and tables"""
        try:
            policies = self.policy_repo.find_all()
            assignments = self.assignment_repo.find_all()

            protected_tables = set(p.table_name for p in policies)
            total_policies = len(policies)

            # Count masking rules (policies with masking type)
            masking_rules = len([p for p in policies if p.policy_type.lower() == "masking"])

            # Active assignments
            active_assignments = len([a for a in assignments if a.is_active])

            coverage_percentage = 100.0 if protected_tables else 0.0

            stats = CoverageStatsDTO(
                total_tables=len(protected_tables),
                protected_tables=len(protected_tables),
                coverage_percentage=coverage_percentage,
                masking_rules_count=masking_rules,
                unprotected_tables=[],
            )

            self.audit_logger.log_success(
                action="get_coverage_stats",
                resource="RLS Coverage",
                details={
                    "protected_tables": len(protected_tables),
                    "total_policies": total_policies,
                    "masking_rules": masking_rules,
                    "active_assignments": active_assignments,
                },
            )

            return Result.ok(stats)

        except AppError as e:
            self.audit_logger.log_failure(
                action="get_coverage_stats",
                resource="RLS Coverage",
                reason=str(e),
            )
            return Result.fail([f"Error calculating coverage stats: {str(e)}"])
