export const rbacQueryKeys = {
  all: ['rbac'] as const,
  roles: () => [...rbacQueryKeys.all, 'roles'] as const,
  roleHierarchy: () => [...rbacQueryKeys.all, 'hierarchy'] as const,
  reconciliationDrift: () => [...rbacQueryKeys.all, 'drift'] as const,
  templates: () => [...rbacQueryKeys.all, 'templates'] as const,
}
