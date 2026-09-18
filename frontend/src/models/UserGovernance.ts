/**
 * Domain models wrapping the user-governance API payloads.
 *
 * Presentation rules (badge variants, formatted labels, derived booleans) live
 * here rather than being recomputed inside each component.
 */

import type {
  CredentialRosterEntry,
  DdlPlan,
  OffboardingCase,
  PartnerAccount,
  PartnerDetails,
  ServiceAccount,
  SoDException,
  SoDScreening,
} from '@/types/user-governance'

export type BadgeVariant = 'primary' | 'success' | 'warning' | 'danger' | 'info' | 'slate'

/** Shared severity-to-badge mapping so every tab colours risk identically. */
export function riskVariant(severity?: string | null): BadgeVariant {
  switch ((severity || '').toUpperCase()) {
    case 'CRITICAL':
      return 'danger'
    case 'HIGH':
      return 'danger'
    case 'MEDIUM':
      return 'warning'
    case 'LOW':
      return 'success'
    default:
      return 'slate'
  }
}

export class DdlPlanModel {
  constructor(private readonly data: DdlPlan) {}

  get statements() {
    return this.data.statements
  }

  get warnings() {
    return this.data.warnings
  }

  get blockers() {
    return this.data.blockers
  }

  get isExecutable(): boolean {
    return this.data.blockers.length === 0 && this.data.statements.length > 0
  }

  /** The plan as a downloadable SQL script. */
  get script(): string {
    return this.data.statements.map((s) => `-- ${s.purpose}\n${s.statement};`).join('\n\n')
  }
}

export class SoDScreeningModel {
  constructor(private readonly data: SoDScreening) {}

  get isCompliant(): boolean {
    return this.data.is_compliant
  }

  get hasCircularDependency(): boolean {
    return !!this.data.circular_dependency?.length
  }

  get conflicts() {
    return this.data.conflicts
  }

  get severity(): string {
    return this.data.severity || 'NONE'
  }

  get severityVariant(): BadgeVariant {
    return this.isCompliant ? 'success' : riskVariant(this.data.severity)
  }

  get statusLabel(): string {
    if (this.hasCircularDependency) return 'CIRCULAR DEPENDENCY'
    return this.isCompliant ? 'PASS' : 'SOD CONFLICT'
  }

  get inheritedConflicts() {
    return this.data.conflicts.filter((c) => c.is_inherited)
  }

  get alternativeRoles(): string[] {
    return this.data.alternative_roles
  }

  get effectiveRoleCount(): number {
    return this.data.direct_roles.length + this.data.inherited_roles.length
  }

  get circularPath(): string {
    return (this.data.circular_dependency || []).join(' -> ')
  }
}

export class SoDExceptionModel {
  constructor(private readonly data: SoDException) {}

  get id(): string {
    return this.data.exception_id
  }

  get awaitingDepartmentHead(): boolean {
    return !this.data.department_head_approver && !this.isRejected
  }

  get awaitingCompliance(): boolean {
    return !this.data.compliance_approver && !this.isRejected
  }

  get isRejected(): boolean {
    return this.data.status === 'REJECTED'
  }

  get isApproved(): boolean {
    return this.data.status === 'APPROVED' || this.data.status === 'EXECUTED'
  }

  get approvalCount(): number {
    return (
      (this.data.department_head_approver ? 1 : 0) + (this.data.compliance_approver ? 1 : 0)
    )
  }

  get statusVariant(): BadgeVariant {
    if (this.isRejected) return 'danger'
    if (this.isApproved) return 'success'
    return 'warning'
  }
}

export class OffboardingCaseModel {
  constructor(private readonly data: OffboardingCase) {}

  get stage(): string {
    return this.data.stage
  }

  get steps() {
    return this.data.steps
  }

  get completedStepCount(): number {
    return this.data.steps.filter((s) => s.status === 'COMPLETED').length
  }

  get progressPercent(): number {
    if (!this.data.steps.length) return 0
    return Math.round((this.completedStepCount / this.data.steps.length) * 100)
  }

  get pendingObjects() {
    return this.data.owned_objects.filter((o) => o.reassignment_status !== 'COMPLETED')
  }

  get objectsMissingTarget() {
    return this.data.owned_objects.filter((o) => !o.target_owner_role)
  }

  get graceDaysRemaining(): number | null {
    if (!this.data.grace_period_expires_at) return null
    const expiry = new Date(this.data.grace_period_expires_at).getTime()
    if (Number.isNaN(expiry)) return null
    return Math.max(0, Math.ceil((expiry - Date.now()) / 86400000))
  }

  get isPurgeUnlocked(): boolean {
    const remaining = this.graceDaysRemaining
    return remaining !== null && remaining === 0 && !this.data.is_shared_service_account
  }

  get stageVariant(): BadgeVariant {
    switch (this.data.stage) {
      case 'PURGED':
        return 'success'
      case 'OWNERSHIP_REASSIGNED':
        return 'info'
      case 'SOFT_LOCKED':
        return 'warning'
      default:
        return 'slate'
    }
  }
}

export class CredentialEntryModel {
  constructor(private readonly data: CredentialRosterEntry) {}

  get id(): string {
    return this.data.identifier
  }

  get isOverdue(): boolean {
    return this.data.rotation_status === 'OVERDUE'
  }

  get lacksMfa(): boolean {
    return this.data.rotation_status === 'NO_MFA'
  }

  get riskVariant(): BadgeVariant {
    return riskVariant(this.data.risk_severity)
  }

  get statusVariant(): BadgeVariant {
    switch (this.data.rotation_status) {
      case 'OVERDUE':
      case 'NO_MFA':
        return 'danger'
      case 'DUE_SOON':
        return 'warning'
      default:
        return 'success'
    }
  }

  /** "180 days" for age-based credentials, "expires in 14d" for tokens. */
  get lifespanLabel(): string {
    if (this.data.age_days !== null && this.data.age_days !== undefined) {
      return `${this.data.age_days} days`
    }
    if (this.data.days_until_expiry !== null && this.data.days_until_expiry !== undefined) {
      return `expires in ${this.data.days_until_expiry}d`
    }
    return 'unknown'
  }

  get shortFingerprint(): string {
    const fingerprint = this.data.fingerprint
    if (!fingerprint) return 'n/a'
    return fingerprint.length > 20
      ? `${fingerprint.slice(0, 12)}...${fingerprint.slice(-4)}`
      : fingerprint
  }

  get isKeyPair(): boolean {
    return this.data.credential_type === 'RSA_KEY_PAIR'
  }
}

export class PartnerAccountModel {
  constructor(private readonly data: PartnerAccount) {}

  private get details(): PartnerDetails {
    return this.data.details || {}
  }

  get id(): string {
    return this.data.partner_id
  }

  get sponsorEmail(): string | null {
    return this.details.internal_sponsor_email || null
  }

  get networkPolicy(): string | null {
    return this.details.network_policy_name || null
  }

  get cidrBlocks(): string[] {
    return this.details.allowed_cidr_blocks || []
  }

  get assignedRole(): string | null {
    return this.details.assigned_role || null
  }

  get contractReference(): string | null {
    return this.details.contract_reference || null
  }

  get maskingEnforced(): boolean {
    return !!this.details.data_masking_enforced
  }

  get daysUntilExpiry(): number | null {
    if (this.details.days_until_expiry !== null && this.details.days_until_expiry !== undefined) {
      return this.details.days_until_expiry
    }
    if (!this.data.expiration_date) return null
    const expiry = new Date(this.data.expiration_date).getTime()
    if (Number.isNaN(expiry)) return null
    return Math.ceil((expiry - Date.now()) / 86400000)
  }

  get risk(): string {
    return this.details.risk || 'LOW'
  }

  get riskVariant(): BadgeVariant {
    return riskVariant(this.risk)
  }

  get statusVariant(): BadgeVariant {
    switch (this.data.connection_status) {
      case 'REVOKED':
      case 'EXPIRED':
        return 'danger'
      case 'EXPIRING':
        return 'warning'
      default:
        return 'success'
    }
  }

  get attestationOverdue(): boolean {
    const due = this.details.attestation_due_at
    if (!due) return true
    const dueAt = new Date(due).getTime()
    return Number.isNaN(dueAt) ? true : dueAt < Date.now()
  }

  /** "2026-08-15 (11d)" for the roster's expiry column. */
  get expiryLabel(): string {
    if (!this.data.expiration_date) return 'not set'
    const date = this.data.expiration_date.slice(0, 10)
    const days = this.daysUntilExpiry
    return days === null ? date : `${date} (${days}d)`
  }
}

export class ServiceAccountModel {
  constructor(private readonly data: ServiceAccount) {}

  get name(): string {
    return this.data.account_name
  }

  get usesPassword(): boolean {
    return this.data.auth_mode === 'PASSWORD'
  }

  get hasInteractiveLogin(): boolean {
    return !!this.data.last_interactive_login
  }

  get isOverPrivileged(): boolean {
    return this.data.over_privileged_roles.length > 0
  }

  get needsRemediation(): boolean {
    return (
      this.usesPassword ||
      this.hasInteractiveLogin ||
      this.isOverPrivileged ||
      !this.data.application_owner ||
      this.data.user_type.toUpperCase() !== 'SERVICE'
    )
  }

  get riskVariant(): BadgeVariant {
    return riskVariant(this.data.risk)
  }

  get authModeLabel(): string {
    switch (this.data.auth_mode) {
      case 'RSA_KEY_PAIR':
        return 'RSA Key-Pair'
      case 'PAT_TOKEN':
        return 'PAT Token'
      case 'PASSWORD':
        return 'Password'
      default:
        return this.data.auth_mode
    }
  }

  get creditLabel(): string {
    return `${this.data.monthly_credit_burn.toLocaleString()} credits`
  }

  get ownerLabel(): string {
    return this.data.application_owner || 'unassigned'
  }
}
