export const settingsQueryKeys = {
  all: ['settings'] as const,
  config: () => [...settingsQueryKeys.all, 'config'] as const,
}
