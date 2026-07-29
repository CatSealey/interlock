import { useQuery } from '@tanstack/react-query'
import { rlsAPI } from '@/lib/api'

export const rlsQueryKeys = {
    all: ['rls'] as const,
    policies: () => [...rlsQueryKeys.all, 'policies'] as const,
    stats: () => [...rlsQueryKeys.all, 'stats'] as const,
}

export function useRLSPolicies() {
    return useQuery({
        queryKey: rlsQueryKeys.policies(),
        queryFn: async () => {
            const { data } = await rlsAPI.getPolicies()
            return data
        },
        staleTime: 60000,
    })
}

export function useRLSStats() {
    return useQuery({
        queryKey: rlsQueryKeys.stats(),
        queryFn: async () => {
            const { data } = await rlsAPI.getStats()
            return data
        },
        staleTime: 60000,
    })
}
