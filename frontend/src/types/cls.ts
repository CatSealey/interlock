export interface CLSPolicy {
    policy_id: string
    policy_name: string
    table_name: string
    database_name?: string
    schema_name?: string
    description: string
    owner?: string
    owner_role_type?: string
    is_enabled: boolean
    workflow_state: string
    columns: Array<{
        table_name: string
        column_name: string
        data_type: string
        sensitivity_level: string
        contains_pii: boolean
    }>
    masking_rules: Array<{
        rule_id: string
        column_id: string
        strategy: string
        parameters: Record<string, unknown>
    }>
}
