"""Pipe status snapshot repository, backed by the JSON control-layer table."""

from typing import Any, Dict
from src.domain.monitoring.contracts import IngestionRepository, PipeStatusDTO
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol


class IngestionRepositoryImpl(GenericJsonRepository[PipeStatusDTO], IngestionRepository):
    """Repository for cached Snowpipe status snapshots, backed by Snowflake."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "MONITORING_INGESTION_PIPES")

    def _to_dict(self, entity: PipeStatusDTO) -> Dict[str, Any]:
        """Convert pipe status to dict for storage."""
        return {
            "pipe_name": entity.pipe_name,
            "status": entity.status,
            "failed_file": entity.failed_file,
            "error_message": entity.error_message,
            "error_count_24h": entity.error_count_24h,
        }

    def _from_dict(self, data: Dict[str, Any]) -> PipeStatusDTO:
        """Convert dict to pipe status DTO."""
        return PipeStatusDTO(
            pipe_name=str(data.get("pipe_name", "")),
            status=str(data.get("status", "UNKNOWN")),
            failed_file=data.get("failed_file"),
            error_message=data.get("error_message"),
            error_count_24h=int(data.get("error_count_24h", 0) or 0),
        )

    def _get_id(self, entity: PipeStatusDTO) -> str:
        """Extract ID from pipe status."""
        return entity.pipe_name
