"""Network Explorer Service - Business logic orchestration"""

from collections import defaultdict
from typing import Dict, List, Optional, Tuple
from src.domain.core.contracts import Result, AuditLogger
from src.domain.auth_network.contracts import NetworkSubnetDTO, NetworkExplorerRepository
from src.domain.auth_network.execution_contracts import AuthNetworkExecutionGateway
from src.domain.auth_network.validators import AuthNetworkValidator
from src.domain.core.exceptions import AppError


class NetworkExplorerService:
    """
    Service for network topology exploration and stale-IP hygiene.

    Single Responsibility: Build the subnet/topology view from login history
    and orchestrate stale-IP purge actions.
    """

    def __init__(
        self,
        explorer_repository: NetworkExplorerRepository,
        gateway: AuthNetworkExecutionGateway,
        validator: AuthNetworkValidator,
        audit_logger: AuditLogger,
    ) -> None:
        """Initialize the component."""
        self.explorer_repo = explorer_repository
        self.gateway = gateway
        self.validator = validator
        self.audit = audit_logger

    def list_topology(self) -> Result[List[NetworkSubnetDTO]]:
        """Build the subnet analysis grid from live login history and network policies."""
        try:
            login_history = self.gateway.get_login_history(hours=24 * 30)
            network_policies = self.gateway.list_network_policies()
        except AppError as e:
            error_msg = f"Failed to build network topology: {str(e)}"
            self.audit.log_failure("LIST_NETWORK_TOPOLOGY", "all", [error_msg])
            return Result[List[NetworkSubnetDTO]](success=False, errors=[error_msg])

        connection_counts, last_seen = self._aggregate_login_history(login_history)
        policy_names = self._policy_names(network_policies)
        subnets = [
            self._build_subnet(ip_address, count, last_seen.get(ip_address), policy_names)
            for ip_address, count in connection_counts.items()
        ]

        self.audit.log_success("LIST_NETWORK_TOPOLOGY", "all")
        return Result[List[NetworkSubnetDTO]](success=True, value=subnets)

    @staticmethod
    def _aggregate_login_history(
        login_history: List[Dict[str, str]]
    ) -> Tuple[Dict[str, int], Dict[str, str]]:
        """Aggregate per-IP connection counts and last-seen timestamps."""
        connection_counts: Dict[str, int] = defaultdict(int)
        last_seen: Dict[str, str] = {}
        for row in login_history:
            client_ip = row.get("CLIENT_IP") or row.get("client_ip")
            if not client_ip:
                continue
            connection_counts[client_ip] += 1
            timestamp = row.get("EVENT_TIMESTAMP") or row.get("event_timestamp")
            is_newer = client_ip not in last_seen or str(timestamp) > last_seen[client_ip]
            if timestamp and is_newer:
                last_seen[client_ip] = str(timestamp)
        return connection_counts, last_seen

    @staticmethod
    def _policy_names(network_policies: List[Dict[str, str]]) -> List[str]:
        """Extract policy names from raw SHOW NETWORK POLICIES rows."""
        names = []
        for policy in network_policies:
            name = policy.get("name") or policy.get("NAME")
            if name:
                names.append(str(name))
        return names

    def _build_subnet(
        self, ip_address: str, count: int, last_active: Optional[str], policy_names: List[str]
    ) -> NetworkSubnetDTO:
        """Build a single NetworkSubnetDTO for an observed IP."""
        risk_score = self.validator.score_cidr_risk(f"{ip_address}/32")
        risk_reason = "STALE_CIDR_BLOCK" if count == 0 else None
        return NetworkSubnetDTO(
            subnet_cidr=f"{ip_address}/32",
            policy_associations=policy_names,
            last_active_timestamp=last_active,
            connection_count_30d=count,
            risk_score=risk_score,
            risk_reason=risk_reason,
        )

    def purge_stale_ip(
        self,
        cidr: str,
        *,
        is_nat_exception: bool = False,
        is_owner_tagged: bool = False,
    ) -> Result[bool]:
        """Purge a stale allowlisted CIDR, honoring NAT-exception guardrails."""
        try:
            existing = self.explorer_repo.find_by_id(cidr)
            connection_count = existing.connection_count_30d if existing else 0

            errors = self.validator.validate_stale_ip_purge(
                cidr,
                connection_count,
                is_nat_exception=is_nat_exception,
                is_owner_tagged=is_owner_tagged,
            )
            if errors:
                self.audit.log_failure("PURGE_STALE_IP", cidr, errors)
                return Result[bool](success=False, errors=errors)

            success = self.explorer_repo.delete(cidr)
        except AppError as e:
            error_msg = f"Failed to purge stale IP: {str(e)}"
            self.audit.log_failure("PURGE_STALE_IP", cidr, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        if not success:
            error_msg = f"Subnet {cidr} not found"
            self.audit.log_failure("PURGE_STALE_IP", cidr, [error_msg])
            return Result[bool](success=False, errors=[error_msg])

        self.audit.log_success("PURGE_STALE_IP", cidr)
        return Result[bool](success=True, value=True)
