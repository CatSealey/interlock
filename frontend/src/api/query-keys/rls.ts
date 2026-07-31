export const rlsQueryKeys = {
  all: ['rls'] as const,
  policies: () => [...rlsQueryKeys.all, 'policies'] as const,
  stats: () => [...rlsQueryKeys.all, 'stats'] as const,
}
