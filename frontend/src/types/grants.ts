export interface Grant {
    role_name: string
    privilege: string
    granted_to: string
    grant_option: boolean
    created_at?: string
}

export interface GrantAction {
    role_name: string
    privilege: string
    action: 'ADD' | 'REVOKE'
    target_role?: string
    dry_run?: boolean
}
