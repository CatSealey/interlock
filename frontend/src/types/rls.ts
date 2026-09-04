export interface RLSPolicy {
  policy_name: string
  table_name: string
  policy_type: string
  expression: string
  database_name?: string
  schema_name?: string
  columns_affected?: string[]
  description?: string
  is_enabled: boolean
  owner?: string
  owner_role_type?: string
}

export interface CoverageStats {
  total_tables: number
  protected_tables: number
  coverage_percentage: number
  masking_rules_count: number
  unprotected_tables: string[]
}
