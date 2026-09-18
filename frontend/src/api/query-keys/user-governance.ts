export const provisioningQueryKeys = {
  all: ['user-provisioning'] as const,
  archetypes: () => [...provisioningQueryKeys.all, 'archetypes'] as const,
  requests: () => [...provisioningQueryKeys.all, 'requests'] as const,
  collisions: (user_name: string, email: string) =>
    [...provisioningQueryKeys.all, 'collisions', user_name, email] as const,
}

export const roleAssignmentQueryKeys = {
  all: ['user-roles'] as const,
  screening: (user_name: string, role_name: string) =>
    [...roleAssignmentQueryKeys.all, 'screening', user_name, role_name] as const,
  timeBound: (user_name?: string) =>
    [...roleAssignmentQueryKeys.all, 'time-bound', user_name ?? 'all'] as const,
  exceptions: (user_name?: string) =>
    [...roleAssignmentQueryKeys.all, 'exceptions', user_name ?? 'all'] as const,
}

export const offboardingQueryKeys = {
  all: ['user-offboarding'] as const,
  queue: () => [...offboardingQueryKeys.all, 'queue'] as const,
  case: (user_name: string) => [...offboardingQueryKeys.all, 'case', user_name] as const,
  ownedObjects: (user_name: string) =>
    [...offboardingQueryKeys.case(user_name), 'owned-objects'] as const,
  stepPlan: (user_name: string, step_id: string) =>
    [...offboardingQueryKeys.case(user_name), 'plan', step_id] as const,
  certificate: (user_name: string) =>
    [...offboardingQueryKeys.case(user_name), 'certificate'] as const,
}

export const credentialQueryKeys = {
  all: ['user-credentials'] as const,
  policy: () => [...credentialQueryKeys.all, 'policy'] as const,
  health: () => [...credentialQueryKeys.all, 'health'] as const,
  roster: () => [...credentialQueryKeys.all, 'roster'] as const,
  passwordAudit: () => [...credentialQueryKeys.all, 'password-audit'] as const,
  rotation: (user_name: string) =>
    [...credentialQueryKeys.all, 'rotation', user_name] as const,
}

export const partnerQueryKeys = {
  all: ['user-partners'] as const,
  roster: () => [...partnerQueryKeys.all, 'roster'] as const,
  summary: () => [...partnerQueryKeys.all, 'summary'] as const,
  orphanedSponsorships: () => [...partnerQueryKeys.all, 'orphaned-sponsorships'] as const,
  isolationPlan: (partner_id: string) =>
    [...partnerQueryKeys.all, 'isolation-plan', partner_id] as const,
  masking: (partner_id: string) => [...partnerQueryKeys.all, 'masking', partner_id] as const,
}

export const serviceAccountQueryKeys = {
  all: ['service-accounts'] as const,
  inventory: (lookback_days: number) =>
    [...serviceAccountQueryKeys.all, 'inventory', lookback_days] as const,
  summary: (lookback_days: number) =>
    [...serviceAccountQueryKeys.all, 'summary', lookback_days] as const,
  costAttribution: (lookback_days: number) =>
    [...serviceAccountQueryKeys.all, 'cost-attribution', lookback_days] as const,
  account: (account_name: string) =>
    [...serviceAccountQueryKeys.all, 'account', account_name] as const,
  remediationPlan: (account_name: string) =>
    [...serviceAccountQueryKeys.account(account_name), 'remediation-plan'] as const,
}
