"""Security policy deployment orchestration."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Protocol

from src.domain.core.contracts import Result
from src.domain.core.exceptions import AppError

from .advanced import ProductionExecutionGuard
from .engine import SecurityEngineAdapter


class SecurityStatementExecutor(Protocol):
    """Persistence contract for executing security statements."""
    def execute(self, sql: str, params: Any | None = None, use_cache: bool = False) -> Any:
        """Execute the execute operation."""
        ...


@dataclass(frozen=True)
class SecurityDeploymentPlan:
    """Immutable record of a security deployment plan."""
    policy_id: str
    environment: str
    statements: list[str]
    determinant_columns: Sequence[str]
    approved: bool = False


class SecurityDeploymentService:
    """Service for orchestrating security policy deployment."""
    def __init__(self, adapter: SecurityEngineAdapter, executor: SecurityStatementExecutor) -> None:
        """Initialize the component."""
        self.adapter = adapter
        self.executor = executor
        self.guard = ProductionExecutionGuard()

    def plan_row_policy(
            self,
            policy_id: str,
            name: str,
            database: str,
            schema: str,
            table: str,
            expression: str,
            determinant_columns: Sequence[str],
            environment: str,
            approved: bool = False,
    ) -> SecurityDeploymentPlan:
        """Execute the plan row policy operation."""
        statements = [
            self.adapter.create_row_access_policy(name, "STRING", expression),
            self.adapter.attach_row_access_policy(
                database, schema, table, name, determinant_columns),
        ]
        return SecurityDeploymentPlan(
            policy_id, environment, statements, determinant_columns, approved)

    def execute(self, plan: SecurityDeploymentPlan) -> Result[list[Any]]:
        """Execute the execute operation."""
        try:
            self.guard.assert_allowed(plan.environment, plan.approved)
            results = [self.executor.execute(
                statement, use_cache=False) for statement in plan.statements]
            return Result.ok(results)
        except AppError as error:
            return Result.fail([str(error)])
