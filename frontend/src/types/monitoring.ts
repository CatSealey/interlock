// TypeScript DTOs mirroring src/domain/monitoring/contracts.py field-for-field.

// One page of a paginated list endpoint. `hasMore` comes from the
// X-Has-More response header (see BaseApiService.getPaged) -- there is no
// total count, since that would cost a second Snowflake query per page.
export interface PagedResult<T> {
  items: T[]
  hasMore: boolean
}

export interface DriftFindingDTO {
  finding_id: string
  entity_type: string
  entity_name: string
  drift_type: string
  detected_grant: string
  risk_severity: string
  remediation_ddl: string
  detected_at?: string | null
  status: string
}

export interface TaskExecutionDTO {
  task_name: string
  state: string
  error_code: string | null
  error_message: string | null
  duration_seconds: number
  child_tasks_affected: string[]
  credit_spike_flag: boolean
  database_name: string
  schema_name: string
}

export interface AlertExecutionDTO {
  alert_name: string
  schedule: string
  condition_result: string
  action_result: string
  error_message: string | null
  last_evaluation_timestamp: string
  database_name: string
  schema_name: string
}

export interface PipeStatusDTO {
  pipe_name: string
  status: string
  failed_file: string | null
  error_message: string | null
  error_count_24h: number
  database_name: string
  schema_name: string
}

export interface TrustFindingDTO {
  finding_id: string
  scanner_package: string
  rule_id: string
  description: string
  severity: string
  status: string
  remediation_ddl?: string | null
  exception_reason?: string | null
  exception_expires_at?: string | null
}

export interface AccessEventDTO {
  query_id: string
  user_name: string
  executing_role: string
  view_accessed: string | null
  base_table_accessed: string | null
  base_columns_read: string[]
  rows_produced: number
  query_text?: string | null
  exfiltration_flag: boolean
}

export interface LoginAnomalyDTO {
  user_name: string
  client_ip: string
  auth_method: string
  error_code: string | null
  error_message: string | null
  timestamp: string
  brute_force_flag: boolean
}

export interface NotificationChannelDTO {
  channel_id: string
  type: string
  endpoint_url: string
  min_severity: string
  subscribed_categories: string[]
  status: string
}

export interface DeliveryAttemptDTO {
  attempt_id: string
  channel_id: string
  payload: string
  attempt_number: number
  status: string
  attempted_at: string
  response_code?: number | null
  error_message?: string | null
  next_retry_at?: string | null
}

export interface MonitoringConfigDTO {
  assigned_warehouse: string
  monthly_credit_cap: number
  schedules: Record<string, string>
  log_retention_days: number
  current_credit_usage: number
}

export interface DashboardSummaryDTO {
  overall_health_pct: number
  rbac_drift_open_findings: number
  task_success_count: number
  task_failure_count: number
  ingestion_running_count: number
  ingestion_error_count: number
  login_success_rate_pct: number
  trust_center_score: number
  active_notification_channels: number
  monthly_credit_cap: number
  current_credit_usage: number
}

export interface ActionResponse {
  success: boolean
}

// Request models (match pydantic BaseModel fields in the API routers)

export interface ModifyConditionRequest {
  condition_sql: string
}

export interface TestConditionRequest {
  condition_sql: string
}

export interface RemediateFindingRequest {
  acknowledge_as_baseline?: boolean
}

export interface CreateChannelRequest {
  channel_type: string
  endpoint_url: string
  min_severity: string
  subscribed_categories: string[]
}

export interface ExceptionRequest {
  justification?: string
  expires_at?: string
  apply_remediation_instead?: boolean
}

export interface UpdateConfigRequest {
  assigned_warehouse: string
  monthly_credit_cap: number
  schedules: Record<string, string>
  log_retention_days: number
}

// Misc response shapes for endpoints that return plain dicts

export interface TaskDagResponse {
  [key: string]: unknown
}

export interface LineageResponse {
  [key: string]: unknown
}

export interface ManualActivityResponse {
  events: Array<Record<string, unknown>>
}

export interface PeriodicReviewResponse {
  [key: string]: unknown
}

export interface PostureScoreResponse {
  score: number
}
