export const userQueryKeys = {
  all: ['user'] as const,
  lists: () => [...userQueryKeys.all, 'list'] as const,
  details: (user_name: string) => [...userQueryKeys.all, 'detail', user_name] as const,
  credentials: (user_name: string) => [...userQueryKeys.details(user_name), 'credentials'] as const,
  partners: (user_name: string) => [...userQueryKeys.details(user_name), 'partners'] as const,
  scim: {
  health: ['scim-health'] as const,
  activity: ['scim-activity'] as const,
  status: ['scim-status'] as const,
  summary: ['scim-summary'] as const,
  }
}
