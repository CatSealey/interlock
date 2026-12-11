export const clsQueryKeys = {
    all: ['cls'] as const,
    policies: () => [...clsQueryKeys.all, 'policies'] as const,
}
