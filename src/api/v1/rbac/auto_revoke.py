"""Auto-revoke and guardrail endpoints.

Split out of rbac.py; the router here is included by it, so paths and
registration order are unchanged.
"""


from fastapi import APIRouter, HTTPException, Depends

from src.domain.rbac.auto_revoke_service import AutoRevokeService
from src.domain.rbac.guardrail_service import (
    GuardrailRule,
    GuardrailService,
    RuleAction,
    RuleSeverity,
)
from src.api.dependencies import (
    get_auto_revoke_service,
    get_guardrail_service,
)
from src.api.v1.rbac.schemas import (
    AutoRevokeConfigRequest,
    AutoRevokeConfigResponse,
    AutoRevokeExecutionResponse,
    AutoRevokeStatusResponse,
    GuardrailRuleRequest,
    GuardrailRuleResponse,
    GuardrailsStatusResponse,
    OperationResponse,
    RuleViolation,
)

router = APIRouter(tags=["rbac"])


# ============================================================================

@router.get("/auto-revoke/config", response_model=AutoRevokeConfigResponse)
async def get_auto_revoke_config(
    auto_revoke_service: AutoRevokeService = Depends(get_auto_revoke_service),
) -> AutoRevokeConfigResponse:
    """Get auto-revoke configuration"""
    config = auto_revoke_service.get_config()
    return AutoRevokeConfigResponse(
        enabled=config.enabled,
        grace_period_days=config.grace_period_days,
        check_frequency_hours=config.check_frequency_hours,
        auto_revoke_on_expiration=config.auto_revoke_on_expiration,
        notify_before_hours=config.notify_before_hours,
        require_approval=config.require_approval,
        max_revocations_per_run=config.max_revocations_per_run,
        created_at=config.created_at,
        updated_at=config.updated_at,
    )


@router.put("/auto-revoke/config", response_model=AutoRevokeConfigResponse)
async def update_auto_revoke_config(
    request: AutoRevokeConfigRequest,
    auto_revoke_service: AutoRevokeService = Depends(get_auto_revoke_service),
) -> AutoRevokeConfigResponse:
    """Update auto-revoke configuration with transaction safety"""
    updates = {k: v for k, v in request.dict().items() if v is not None}
    result = auto_revoke_service.update_config(updates)

    if result.success and result.data:
        config = result.data
        return AutoRevokeConfigResponse(
            enabled=config.enabled,
            grace_period_days=config.grace_period_days,
            check_frequency_hours=config.check_frequency_hours,
            auto_revoke_on_expiration=config.auto_revoke_on_expiration,
            notify_before_hours=config.notify_before_hours,
            require_approval=config.require_approval,
            max_revocations_per_run=config.max_revocations_per_run,
            created_at=config.created_at,
            updated_at=config.updated_at,
        )
    else:
        raise HTTPException(
            status_code=400, detail="; ".join(result.errors or ["Failed to update config"])
        )


@router.get("/auto-revoke/status", response_model=AutoRevokeStatusResponse)
async def get_auto_revoke_status(
    auto_revoke_service: AutoRevokeService = Depends(get_auto_revoke_service),
) -> AutoRevokeStatusResponse:
    """Get comprehensive auto-revoke status including expiring/expired bindings"""
    status = auto_revoke_service.get_expiration_status()
    config = auto_revoke_service.get_config()

    return AutoRevokeStatusResponse(
        enabled=status.get("enabled", True),
        total_bindings=status.get("total_bindings", 0),
        expiring_soon_count=status.get("expiring_soon_count", 0),
        expired_count=status.get("expired_count", 0),
        config=AutoRevokeConfigResponse(
            enabled=config.enabled,
            grace_period_days=config.grace_period_days,
            check_frequency_hours=config.check_frequency_hours,
            auto_revoke_on_expiration=config.auto_revoke_on_expiration,
            notify_before_hours=config.notify_before_hours,
            require_approval=config.require_approval,
            max_revocations_per_run=config.max_revocations_per_run,
            created_at=config.created_at,
            updated_at=config.updated_at,
        ),
        expiring_soon=status.get("expiring_soon", []),
        expired=status.get("expired", []),
    )


@router.post("/auto-revoke/trigger", response_model=AutoRevokeExecutionResponse)
async def trigger_auto_revoke(
    dry_run: bool = True,
    auto_revoke_service: AutoRevokeService = Depends(get_auto_revoke_service),
) -> AutoRevokeExecutionResponse:
    """
    Manually trigger auto-revoke operation with transaction safety.

    Supports dry-run mode to preview changes without applying them.
    """
    result = auto_revoke_service.revoke_expired_bindings(dry_run=dry_run)

    if result.success and result.data:
        data = result.data
        return AutoRevokeExecutionResponse(
            success=True,
            revoked_count=data.get("revoked_count", 0),
            failed_count=data.get("failed_count", 0),
            total_expired=data.get("total_expired", 0),
            errors=data.get("errors"),
            message=data.get("message", ""),
            dry_run=data.get("dry_run", dry_run),
            planned_revocations=data.get("planned_revocations"),
        )
    else:
        raise HTTPException(
            status_code=400,
            detail="; ".join(result.errors or ["Failed to trigger auto-revoke"]),
        )


@router.get("/guardrails", response_model=GuardrailsStatusResponse)
async def get_guardrail_rules(
    guardrail_service: GuardrailService = Depends(get_guardrail_service),
) -> GuardrailsStatusResponse:
    """Get all guardrail rules and violations"""
    rules = guardrail_service.list_rules()
    enabled_rules = guardrail_service.list_rules(enabled_only=True)
    violations = guardrail_service.validate_all_roles()

    unresolved_violations = [v for v in violations if not v.resolved]

    return GuardrailsStatusResponse(
        total_rules=len(rules),
        enabled_rules=len(enabled_rules),
        total_violations=len(violations),
        unresolved_violations=len(unresolved_violations),
        rules=[
            GuardrailRuleResponse(
                rule_id=r.rule_id,
                name=r.name,
                description=r.description,
                rule_type=r.rule_type,
                enabled=r.enabled,
                condition=r.condition,
                action=r.action.value,
                severity=r.severity.value,
                created_at=r.created_at,
                updated_at=r.updated_at,
                created_by=r.created_by,
                tags=r.tags,
            )
            for r in rules
        ],
        violations=[
            RuleViolation(
                violation_id=v.violation_id,
                rule_id=v.rule_id,
                rule_name=v.rule_name,
                severity=v.severity.value,
                subject=v.subject,
                subject_type=v.subject_type,
                description=v.description,
                details=v.details,
                created_at=v.created_at,
                resolved=v.resolved,
            )
            for v in violations[:50]
        ],
    )


@router.post("/guardrails", response_model=GuardrailRuleResponse)
async def create_guardrail_rule(
    request: GuardrailRuleRequest,
    guardrail_service: GuardrailService = Depends(get_guardrail_service),
) -> GuardrailRuleResponse:
    """Create a new guardrail rule with validation"""
    rule = GuardrailRule(
        rule_id=request.rule_id,
        name=request.name,
        description=request.description,
        rule_type=request.rule_type,
        enabled=request.enabled,
        condition=request.condition,
        action=RuleAction(request.action),
        severity=RuleSeverity(request.severity),
        created_by=request.created_by,
        tags=request.tags,
    )

    result = guardrail_service.create_rule(rule)

    if result.success and result.data:
        r = result.data
        return GuardrailRuleResponse(
            rule_id=r.rule_id,
            name=r.name,
            description=r.description,
            rule_type=r.rule_type,
            enabled=r.enabled,
            condition=r.condition,
            action=r.action.value,
            severity=r.severity.value,
            created_at=r.created_at,
            updated_at=r.updated_at,
            created_by=r.created_by,
            tags=r.tags,
        )
    else:
        raise HTTPException(
            status_code=400, detail="; ".join(result.errors or ["Failed to create rule"])
        )


@router.delete("/guardrails/{rule_id}", response_model=OperationResponse)
async def delete_guardrail_rule(
    rule_id: str,
    guardrail_service: GuardrailService = Depends(get_guardrail_service),
) -> OperationResponse:
    """Delete a guardrail rule"""
    result = guardrail_service.delete_rule(rule_id)

    if result.success:
        return OperationResponse(
            success=True,
            message=f"Guardrail rule {rule_id} deleted successfully",
        )
    else:
        raise HTTPException(
            status_code=400, detail="; ".join(result.errors or ["Failed to delete rule"])
        )
