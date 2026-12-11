"""Persistence contract for CLS policies."""

from typing import Dict, List, Optional, Protocol, Tuple
from .models import CLSPolicy


class CLSExecutionGateway(Protocol):
    """Provider capabilities for deploying masking policies.

    Kept separate from CLSPolicyRepository: the repository tracks this app's
    governance record of a policy, this gateway is what actually creates the
    real object in the provider. Optional at the service level so a provider
    without support (or no client configured) degrades to the governance
    record alone rather than failing every masking-rule creation.
    """

    provider: str

    def get_column_types(
            self, database_name: str, schema_name: str, table_name: str) -> Dict[str, str]:
        """Column name -> provider data type, for typing a policy's argument."""
        ...

    def sql_create_masking_policy(
        self, database_name: str, schema_name: str, policy_name: str,
        data_type: str, expression: str, comment: str = "",
    ) -> str:
        """Statement creating (or replacing) a masking policy."""
        ...

    def sql_drop_masking_policy(
            self, database_name: str, schema_name: str, policy_name: str) -> str:
        """Statement dropping a masking policy."""
        ...

    def sql_set_masking_policy_on_column(
        self, database_name: str, schema_name: str, table_name: str,
        column_name: str, policy_name: str,
    ) -> str:
        """Statement attaching a masking policy to a column."""
        ...

    def sql_unset_masking_policy_on_column(
        self, database_name: str, schema_name: str, table_name: str, column_name: str,
    ) -> str:
        """Statement detaching whatever masking policy is on a column."""
        ...

    def get_masking_policy_references(
            self, database_name: str, schema_name: str, table_name: str) -> Dict[str, str]:
        """Column name -> masking policy name, for columns with one attached."""
        ...

    def execute(self, sql: str) -> Tuple[bool, str]:
        """Run a statement built by this gateway. Returns (success, error)."""
        ...


class CLSPolicyRepository(Protocol):
    """Persistence contract for CLS policies."""
    def save(self, entity: CLSPolicy) -> CLSPolicy:
        """Save a CLS policy to the repository."""
        ...

    def find_all(self) -> List[CLSPolicy]:
        """Return find all."""
        ...

    def find_by_id(self, entity_id: str) -> Optional[CLSPolicy]:
        """Find a CLS policy by its ID."""
        ...

    def delete(self, entity_id: str) -> bool:
        """Delete a CLS policy by its ID. Returns True if deleted, False otherwise."""
        ...
