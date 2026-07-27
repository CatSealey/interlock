export interface RoleHierarchyNode {
    role_name: string
    role_scope: string
    parent_role: string | null
    is_app_managed: boolean
    children: RoleHierarchyNode[]
}

export interface RoleHierarchyResponse {
    roles: RoleHierarchyNode[]
    total_count: number
}

export interface DriftItem {
    role_name: string
    expected_state: string
    actual_state: string
    severity: string
    details: Record<string, any>
}

export interface ReconciliationDriftResponse {
    drift_count: number
    drift_items: DriftItem[]
    last_reconciliation: string | null
    health_score: number
}
