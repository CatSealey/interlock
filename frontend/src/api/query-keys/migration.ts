export const migrationQueryKeys = {
  all: ['migration'] as const,
  assessment: () => [...migrationQueryKeys.all, 'assessment'] as const,
  sectors: () => [...migrationQueryKeys.all, 'sectors'] as const,
  sector: (id: string) => [...migrationQueryKeys.all, 'sector', id] as const,
  cleanupPreview: (key: string) => [...migrationQueryKeys.all, 'cleanup-preview', key] as const,
  validation: (key: string) => [...migrationQueryKeys.all, 'validation', key] as const,
}
