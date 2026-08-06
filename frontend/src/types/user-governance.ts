/**
 * Types for the User Management governance endpoints.
 *
 * Split by tab so each consumer imports only the interfaces it uses, and kept
 * in sync with `src/api/v1/user_governance_schemas.py`.
 */

// ============================================================================
// SHARED
// ============================================================================

export interface DdlStatement {
  statement: string
  purpose: string
}

export interface DdlPlan {
  statements: DdlStatement[]
  warnings: string[]
  blockers: string[]
}

export interface ExecutionOutcome {
  executed: string[]
  failed: string[]
  errors: string[]
}

export type RiskSeverity = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'

// ============================================================================
// TAB 1 - PROVISIONING
// ============================================================================

export type IdentityType = 'HUMAN_SSO' | 'SERVICE_PRINCIPAL' | 'BREAK_GLASS_ADMIN'

export interface ProvisioningArchetype {
  identity_type: string
  label: string
  description: string
  user_type: string
  auth_policy: string
  requires_sso: boolean
  requires_mfa: boolean
  requires_local_password: boolean
  requires_key_pair: boolean
  requires_owner_email: boolean
  blocks_browser_login: boolean
  default_secondary_roles: string
  requires_dual_approval: boolean
  password_max_age_days?: number | null
}

export interface ScimAttributes {
  department?: string | null
  region?: string | null
  cost_center?: string | null
  manager?: string | null
  external_id?: string | null
}

export interface ProvisioningRequestPayload {
  user_name: string
  email: string
  identity_type: string
  request_id?: string
  login_name?: string
  display_name?: string
  first_name?: string
  last_name?: string
  default_warehouse?: string
  default_namespace?: string
  default_role?: string
  comment?: string
  application_owner?: string
  business_justification?: string
  rsa_public_key?: string
  provisioning_source?: string
  scim_attributes?: ScimAttributes
  requested_by?: string
}

export interface ProvisioningRequest extends ProvisioningRequestPayload {
  request_id: string
  provisioning_source: string
  provisioning_status: string
  scim_attributes: ScimAttributes
  approvals: string[]
  created_at?: string | null
  executed_at?: string | null
}

export interface IdentityCollision {
  existing_user_name: string
  existing_email?: string | null
  match_reason: string
  suggested_alias?: string | null
}

// ============================================================================
// TAB 2 - ROLE & SOD ASSIGNMENT
// ============================================================================

export interface SoDConflict {
  rule_id: string
  rule_name: string
  severity: string
  conflicting_role: string
  is_inherited: boolean
  inheritance_path: string[]
  risk_impact?: string | null
}

export interface SoDScreening {
  user_name: string
  proposed_role: string
  is_compliant: boolean
  severity?: string | null
  conflicts: SoDConflict[]
  direct_roles: string[]
  inherited_roles: string[]
  circular_dependency?: string[] | null
  alternative_roles: string[]
}

export interface RoleAssignmentPayload {
  user_name: string
  role_name: string
  justification?: string
  expiration_days?: number
  expiration_date?: string
  override_exception_id?: string
}

export interface RoleAssignmentResult {
  user_name: string
  role_name: string
  binding_id: string
  expiration_date?: string | null
}

export interface TimeBoundAssignment {
  user_name: string
  role_name: string
  expiration_date: string
  days_remaining: number
  binding_id?: string | null
}

export type ApproverRole = 'DEPARTMENT_HEAD' | 'COMPLIANCE_OFFICER'

export interface SoDException {
  exception_id: string
  user_name: string
  role_name: string
  conflict_rule_id: string
  severity: string
  justification: string
  status: string
  expiration_date?: string | null
  created_at?: string | null
  requested_by?: string | null
  department_head_approver?: string | null
  department_head_approved_at?: string | null
  compliance_approver?: string | null
  compliance_approved_at?: string | null
  rejected_by?: string | null
  rejection_reason?: string | null
  executed_at?: string | null
}

export interface ExceptionRequestPayload {
  user_name: string
  role_name: string
  justification: string
  requested_by?: string
  expiration_days?: number
}

export interface ExpiredRevocationResult {
  revoked: string[]
  failed: string[]
}

// ============================================================================
// TAB 3 - OFFBOARDING
// ============================================================================

export type OffboardingStepId =
  | 'SOFT_LOCK'
  | 'REVOKE_ROLES'
  | 'REASSIGN_OBJECTS'
  | 'DROP_IDENTITY'

export interface OwnedObject {
  object_name: string
  object_type: string
  target_owner_role?: string | null
  reassignment_status: string
}

export interface OffboardingStep {
  step_id: string
  label: string
  status: string
  executed_at?: string | null
  error?: string | null
}

export interface OffboardingCase {
  case_id: string
  user_name: string
  stage: string
  reason?: string | null
  idp_deactivated_at?: string | null
  created_at?: string | null
  updated_at?: string | null
  grace_period_expires_at?: string | null
  reassignment_target_role?: string | null
  is_shared_service_account: boolean
  application_owner?: string | null
  steps: OffboardingStep[]
  owned_objects: OwnedObject[]
  revoked_roles: string[]
  aborted_sessions: string[]
}

export interface OffboardingCertificate {
  case_id: string
  user_name: string
  stage: string
  generated_at: string
  reason?: string | null
  idp_deactivated_at?: string | null
  grace_period_expires_at?: string | null
  steps: OffboardingStep[]
  revoked_roles: string[]
  reassigned_objects: OwnedObject[]
  aborted_sessions: string[]
}

export interface OpenCasePayload {
  user_name: string
  reason?: string
  idp_deactivated_at?: string
  reassignment_target_role?: string
  is_shared_service_account?: boolean
  application_owner?: string
}

// ============================================================================
// TAB 4 - CREDENTIALS & TOKENS
// ============================================================================

export type CredentialType = 'RSA_KEY_PAIR' | 'PAT_TOKEN' | 'LOCAL_PASSWORD'

export interface CredentialPolicy {
  key_pair_max_age_days: number
  pat_max_days_employee: number
  pat_max_days_contractor: number
  password_max_age_days: number
  warn_within_days: number
}

export interface CredentialRosterEntry {
  identifier: string
  user_name: string
  user_type: string
  credential_type: string
  age_days?: number | null
  lifespan_days?: number | null
  rotation_status: string
  risk_severity: string
  fingerprint?: string | null
  expires_at?: string | null
  days_until_expiry?: number | null
  has_mfa: boolean
  has_secondary_key_staged: boolean
  owner_email?: string | null
}

export interface CredentialHealth {
  active_key_pairs: number
  overdue_key_rotations: number
  active_pats: number
  expiring_pats: number
  password_users: number
  password_users_without_mfa: number
  rotation_compliance_rate: number
}

export interface KeyRotation {
  rotation_id: string
  user_name: string
  stage: string
  primary_fingerprint?: string | null
  secondary_fingerprint?: string | null
  staged_at?: string | null
  verified_at?: string | null
  completed_at?: string | null
  initiated_by?: string | null
  client_application?: string | null
  notes?: string | null
}

export interface StageKeyPayload {
  public_key: string
  client_application?: string
  initiated_by?: string
}

export interface EnforcementResult {
  count: number
  flagged_users: string[]
  revoked: string[]
  errors: string[]
}

// ============================================================================
// TAB 5 - PARTNER ACCESS
// ============================================================================

export interface PartnerDetails {
  internal_sponsor_email?: string | null
  assigned_role?: string | null
  allowed_cidr_blocks?: string[] | null
  network_policy_name?: string | null
  contract_reference?: string | null
  data_masking_enforced?: boolean | null
  last_attestation_at?: string | null
  attestation_due_at?: string | null
  last_attested_by?: string | null
  days_until_expiry?: number | null
  risk?: string | null
  registered_at?: string | null
}

export interface PartnerAccount {
  partner_id: string
  partner_name: string
  user_name: string
  partner_type: string
  connection_status: string
  expiration_date?: string | null
  is_active: boolean
  details?: PartnerDetails | null
}

export interface PartnerSummary {
  active_partner_users: number
  expiring_within_14_days: number
  unassigned_sponsor: number
  missing_ip_policy: number
  attestation_overdue: number
  masking_gaps: number
}

export interface RegisterPartnerPayload {
  user_name: string
  vendor_organization: string
  internal_sponsor_email: string
  contract_expiration_date: string
  assigned_role?: string
  allowed_cidr_blocks?: string[]
  network_policy_name?: string
  contract_reference?: string
  data_masking_enforced?: boolean
}

export interface MaskingVerification {
  partner_id: string
  assigned_role?: string | null
  data_masking_enforced: boolean
  masked_roles: string[]
}

export interface ExpirationAudit {
  torn_down: string[]
  warnings: string[]
  errors: string[]
}

// ============================================================================
// TAB 6 - SERVICE ACCOUNTS
// ============================================================================

export type BatchCadence = 'CONTINUOUS' | 'DAILY' | 'QUARTERLY' | 'ANNUAL'

export interface ServiceAccount {
  account_name: string
  user_type: string
  auth_mode: string
  integration_tool?: string | null
  application_owner?: string | null
  business_unit?: string | null
  batch_cadence: string
  interactive_login_blocked: boolean
  last_interactive_login?: string | null
  monthly_credit_burn: number
  granted_roles: string[]
  over_privileged_roles: string[]
  risk: string
  findings: string[]
  is_registered: boolean
  is_enabled: boolean
}

export interface ServiceAccountSummary {
  service_principals: number
  key_pair_authenticated: number
  interactive_logins_detected: number
  unregistered_owners: number
  over_privileged: number
  total_monthly_credits: number
}

export interface ServiceAccountRegistrationPayload {
  account_name: string
  integration_tool?: string
  application_owner?: string
  business_unit?: string
  batch_cadence?: string
  cost_center?: string
  notes?: string
  registered_by?: string
}

export interface ServiceAccountRegistration extends ServiceAccountRegistrationPayload {
  batch_cadence: string
  registered_at?: string | null
}
