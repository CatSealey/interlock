export const grantsQueryKeys = {
  all: ['grants'] as const,
  byRole: (roleName: string) => [...grantsQueryKeys.all, 'role', roleName] as const,
}
