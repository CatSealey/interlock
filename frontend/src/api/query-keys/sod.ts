export const sodQueryKeys = {
  all: ['sod'] as const,
  constraints: () => [...sodQueryKeys.all, 'constraints'] as const,
  violations: () => [...sodQueryKeys.all, 'violations'] as const,
}
