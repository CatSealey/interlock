export const healthChecksQueryKeys = {
  all: ['health-checks'] as const,
  overview: () => [...healthChecksQueryKeys.all, 'overview'] as const,
  scans: () => [...healthChecksQueryKeys.all, 'scans'] as const,
  violations: (scanId?: string, severity?: string) =>
    [...healthChecksQueryKeys.all, 'violations', scanId ?? null, severity ?? null] as const,
}
