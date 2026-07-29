import { useQuery } from '@tanstack/react-query'
import { authNetworkAPI } from '@/lib/api'

export const authNetworkQueryKeys = {
    all: ['auth-network'] as const,
    networkPolicies: () => [...authNetworkQueryKeys.all, 'network-policies'] as const,
    authPolicies: () => [...authNetworkQueryKeys.all, 'auth-policies'] as const,
}

export function useNetworkPolicies() {
    return useQuery({
        queryKey: authNetworkQueryKeys.networkPolicies(),
        queryFn: async () => {
            const { data } = await authNetworkAPI.getNetworkPolicies()
            return data
        },
        staleTime: 60000,
    })
}

export function useAuthPolicies() {
    return useQuery({
        queryKey: authNetworkQueryKeys.authPolicies(),
        queryFn: async () => {
            const { data } = await authNetworkAPI.getAuthPolicies()
            return data
        },
        staleTime: 60000,
    })
}
