export const autoRevokeQueryKeys = {
  all: ['auto-revoke'] as const,
  config: () => ['auto-revoke', 'config'] as const,
  rules: () => ['auto-revoke', 'rules'] as const,
  expired: () => ['auto-revoke', 'expired'] as const,
}
