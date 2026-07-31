export const setupQueryKeys = {
  all: ['setup'] as const,
  status: () => [...setupQueryKeys.all, 'status'] as const,
}
