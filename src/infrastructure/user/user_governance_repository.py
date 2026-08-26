"""Repository implementations for the user-management governance workflows."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from src.domain.user.governance_contracts import (
    ROTATION_STAGE_COMPLETED,
    KeyRotationDTO,
    OffboardingCaseDTO,
    OffboardingStepDTO,
    OwnedObjectDTO,
    ProvisioningRequestDTO,
    ScimAttributesDTO,
    ServiceAccountRegistrationDTO,
    SoDExceptionRequestDTO,
)
from src.infrastructure.persistence.json_repository import GenericJsonRepository
from src.infrastructure.ports.database_client import DatabaseClientProtocol

logger = logging.getLogger(__name__)


class ProvisioningRequestRepositoryImpl(GenericJsonRepository[ProvisioningRequestDTO]):
    """Persistence for staged provisioning requests."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "PROVISIONING_REQUESTS")

    def _to_dict(self, entity: ProvisioningRequestDTO) -> Dict[str, Any]:
        """Execute the to dict operation."""
        return {
            "request_id": entity.request_id,
            "user_name": entity.user_name,
            "email": entity.email,
            "identity_type": entity.identity_type,
            "login_name": entity.login_name,
            "display_name": entity.display_name,
            "first_name": entity.first_name,
            "last_name": entity.last_name,
            "default_warehouse": entity.default_warehouse,
            "default_namespace": entity.default_namespace,
            "default_role": entity.default_role,
            "comment": entity.comment,
            "application_owner": entity.application_owner,
            "business_justification": entity.business_justification,
            "rsa_public_key": entity.rsa_public_key,
            "provisioning_source": entity.provisioning_source,
            "provisioning_status": entity.provisioning_status,
            "scim_attributes": {
                "department": entity.scim_attributes.department,
                "region": entity.scim_attributes.region,
                "cost_center": entity.scim_attributes.cost_center,
                "manager": entity.scim_attributes.manager,
                "external_id": entity.scim_attributes.external_id,
            },
            "approvals": entity.approvals,
            "created_at": entity.created_at,
            "executed_at": entity.executed_at,
            "requested_by": entity.requested_by,
        }

    def _from_dict(self, data: Dict[str, Any]) -> ProvisioningRequestDTO:
        """Execute the from dict operation."""
        attributes = data.get("scim_attributes") or {}
        return ProvisioningRequestDTO(
            request_id=data["request_id"],
            user_name=data["user_name"],
            email=data.get("email", ""),
            identity_type=data["identity_type"],
            login_name=data.get("login_name"),
            display_name=data.get("display_name"),
            first_name=data.get("first_name"),
            last_name=data.get("last_name"),
            default_warehouse=data.get("default_warehouse"),
            default_namespace=data.get("default_namespace"),
            default_role=data.get("default_role"),
            comment=data.get("comment"),
            application_owner=data.get("application_owner"),
            business_justification=data.get("business_justification"),
            rsa_public_key=data.get("rsa_public_key"),
            provisioning_source=data.get("provisioning_source", "MANUAL"),
            provisioning_status=data.get("provisioning_status", "DRAFT"),
            scim_attributes=ScimAttributesDTO(
                department=attributes.get("department"),
                region=attributes.get("region"),
                cost_center=attributes.get("cost_center"),
                manager=attributes.get("manager"),
                external_id=attributes.get("external_id"),
            ),
            approvals=list(data.get("approvals") or []),
            created_at=data.get("created_at"),
            executed_at=data.get("executed_at"),
            requested_by=data.get("requested_by"),
        )

    def _get_id(self, entity: ProvisioningRequestDTO) -> str:
        """Execute the get id operation."""
        return entity.request_id


class SoDExceptionRequestRepositoryImpl(GenericJsonRepository[SoDExceptionRequestDTO]):
    """Persistence for SoD exception requests."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "SOD_EXCEPTION_REQUESTS")

    def _to_dict(self, entity: SoDExceptionRequestDTO) -> Dict[str, Any]:
        """Execute the to dict operation."""
        return {
            "exception_id": entity.exception_id,
            "user_name": entity.user_name,
            "role_name": entity.role_name,
            "conflict_rule_id": entity.conflict_rule_id,
            "severity": entity.severity,
            "justification": entity.justification,
            "status": entity.status,
            "expiration_date": entity.expiration_date,
            "created_at": entity.created_at,
            "requested_by": entity.requested_by,
            "department_head_approver": entity.department_head_approver,
            "department_head_approved_at": entity.department_head_approved_at,
            "compliance_approver": entity.compliance_approver,
            "compliance_approved_at": entity.compliance_approved_at,
            "rejected_by": entity.rejected_by,
            "rejection_reason": entity.rejection_reason,
            "executed_at": entity.executed_at,
        }

    def _from_dict(self, data: Dict[str, Any]) -> SoDExceptionRequestDTO:
        """Execute the from dict operation."""
        return SoDExceptionRequestDTO(
            exception_id=data["exception_id"],
            user_name=data["user_name"],
            role_name=data["role_name"],
            conflict_rule_id=data.get("conflict_rule_id", ""),
            severity=data.get("severity", "HIGH"),
            justification=data.get("justification", ""),
            status=data.get("status", "PENDING_APPROVAL"),
            expiration_date=data.get("expiration_date"),
            created_at=data.get("created_at"),
            requested_by=data.get("requested_by"),
            department_head_approver=data.get("department_head_approver"),
            department_head_approved_at=data.get("department_head_approved_at"),
            compliance_approver=data.get("compliance_approver"),
            compliance_approved_at=data.get("compliance_approved_at"),
            rejected_by=data.get("rejected_by"),
            rejection_reason=data.get("rejection_reason"),
            executed_at=data.get("executed_at"),
        )

    def _get_id(self, entity: SoDExceptionRequestDTO) -> str:
        """Execute the get id operation."""
        return entity.exception_id

    def find_by_user(self, user_name: str) -> List[SoDExceptionRequestDTO]:
        """Exception requests raised for one user."""
        return [
            e
            for e in self.find_all()
            if e.user_name.upper() == (user_name or "").upper()
        ]


class OffboardingCaseRepositoryImpl(GenericJsonRepository[OffboardingCaseDTO]):
    """Persistence for offboarding lifecycle cases."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "OFFBOARDING_CASES")

    def _to_dict(self, entity: OffboardingCaseDTO) -> Dict[str, Any]:
        """Execute the to dict operation."""
        return {
            "case_id": entity.case_id,
            "user_name": entity.user_name,
            "stage": entity.stage,
            "reason": entity.reason,
            "idp_deactivated_at": entity.idp_deactivated_at,
            "created_at": entity.created_at,
            "updated_at": entity.updated_at,
            "grace_period_expires_at": entity.grace_period_expires_at,
            "reassignment_target_role": entity.reassignment_target_role,
            "is_shared_service_account": entity.is_shared_service_account,
            "application_owner": entity.application_owner,
            "steps": [
                {
                    "step_id": s.step_id,
                    "label": s.label,
                    "status": s.status,
                    "executed_at": s.executed_at,
                    "error": s.error,
                }
                for s in entity.steps
            ],
            "owned_objects": [
                {
                    "object_name": o.object_name,
                    "object_type": o.object_type,
                    "target_owner_role": o.target_owner_role,
                    "reassignment_status": o.reassignment_status,
                }
                for o in entity.owned_objects
            ],
            "revoked_roles": entity.revoked_roles,
            "aborted_sessions": entity.aborted_sessions,
        }

    def _from_dict(self, data: Dict[str, Any]) -> OffboardingCaseDTO:
        """Execute the from dict operation."""
        return OffboardingCaseDTO(
            case_id=data["case_id"],
            user_name=data["user_name"],
            stage=data.get("stage", "PENDING"),
            reason=data.get("reason"),
            idp_deactivated_at=data.get("idp_deactivated_at"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            grace_period_expires_at=data.get("grace_period_expires_at"),
            reassignment_target_role=data.get("reassignment_target_role"),
            is_shared_service_account=bool(data.get("is_shared_service_account")),
            application_owner=data.get("application_owner"),
            steps=[
                OffboardingStepDTO(
                    step_id=s["step_id"],
                    label=s.get("label", s["step_id"]),
                    status=s.get("status", "PENDING"),
                    executed_at=s.get("executed_at"),
                    error=s.get("error"),
                )
                for s in (data.get("steps") or [])
            ],
            owned_objects=[
                OwnedObjectDTO(
                    object_name=o["object_name"],
                    object_type=o.get("object_type", "UNKNOWN"),
                    target_owner_role=o.get("target_owner_role"),
                    reassignment_status=o.get("reassignment_status", "PENDING"),
                )
                for o in (data.get("owned_objects") or [])
            ],
            revoked_roles=list(data.get("revoked_roles") or []),
            aborted_sessions=list(data.get("aborted_sessions") or []),
        )

    def _get_id(self, entity: OffboardingCaseDTO) -> str:
        """Execute the get id operation."""
        return entity.case_id

    def find_by_user(self, user_name: str) -> Optional[OffboardingCaseDTO]:
        """The most recent case for one user."""
        cases = [
            c
            for c in self.find_all()
            if c.user_name.upper() == (user_name or "").upper()
        ]
        cases.sort(key=lambda c: c.created_at or "", reverse=True)
        return cases[0] if cases else None


class KeyRotationRepositoryImpl(GenericJsonRepository[KeyRotationDTO]):
    """Persistence for dual key-pair rotations."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "KEY_ROTATIONS")

    def _to_dict(self, entity: KeyRotationDTO) -> Dict[str, Any]:
        """Execute the to dict operation."""
        return {
            "rotation_id": entity.rotation_id,
            "user_name": entity.user_name,
            "stage": entity.stage,
            "primary_fingerprint": entity.primary_fingerprint,
            "secondary_fingerprint": entity.secondary_fingerprint,
            "staged_at": entity.staged_at,
            "verified_at": entity.verified_at,
            "completed_at": entity.completed_at,
            "initiated_by": entity.initiated_by,
            "client_application": entity.client_application,
            "notes": entity.notes,
        }

    def _from_dict(self, data: Dict[str, Any]) -> KeyRotationDTO:
        """Execute the from dict operation."""
        return KeyRotationDTO(
            rotation_id=data["rotation_id"],
            user_name=data["user_name"],
            stage=data.get("stage", "NOT_STARTED"),
            primary_fingerprint=data.get("primary_fingerprint"),
            secondary_fingerprint=data.get("secondary_fingerprint"),
            staged_at=data.get("staged_at"),
            verified_at=data.get("verified_at"),
            completed_at=data.get("completed_at"),
            initiated_by=data.get("initiated_by"),
            client_application=data.get("client_application"),
            notes=data.get("notes"),
        )

    def _get_id(self, entity: KeyRotationDTO) -> str:
        """Execute the get id operation."""
        return entity.rotation_id

    def find_active_by_user(self, user_name: str) -> Optional[KeyRotationDTO]:
        """The rotation still in flight for one user, if any."""
        rotations = [
            r
            for r in self.find_all()
            if r.user_name.upper() == (user_name or "").upper()
            and r.stage != ROTATION_STAGE_COMPLETED
        ]
        rotations.sort(key=lambda r: r.staged_at or "", reverse=True)
        return rotations[0] if rotations else None


class ServiceAccountRegistryRepositoryImpl(
    GenericJsonRepository[ServiceAccountRegistrationDTO]
):
    """Persistence for service-account governance metadata."""

    def __init__(self, client: DatabaseClientProtocol) -> None:
        """Initialize the component."""
        super().__init__(client, "SERVICE_ACCOUNT_REGISTRY")

    def _to_dict(self, entity: ServiceAccountRegistrationDTO) -> Dict[str, Any]:
        """Execute the to dict operation."""
        return {
            "account_name": entity.account_name,
            "integration_tool": entity.integration_tool,
            "application_owner": entity.application_owner,
            "business_unit": entity.business_unit,
            "batch_cadence": entity.batch_cadence,
            "cost_center": entity.cost_center,
            "notes": entity.notes,
            "registered_at": entity.registered_at,
            "registered_by": entity.registered_by,
        }

    def _from_dict(self, data: Dict[str, Any]) -> ServiceAccountRegistrationDTO:
        """Execute the from dict operation."""
        return ServiceAccountRegistrationDTO(
            account_name=data["account_name"],
            integration_tool=data.get("integration_tool"),
            application_owner=data.get("application_owner"),
            business_unit=data.get("business_unit"),
            batch_cadence=data.get("batch_cadence", "CONTINUOUS"),
            cost_center=data.get("cost_center"),
            notes=data.get("notes"),
            registered_at=data.get("registered_at"),
            registered_by=data.get("registered_by"),
        )

    def _get_id(self, entity: ServiceAccountRegistrationDTO) -> str:
        """Execute the get id operation."""
        return entity.account_name.upper()
