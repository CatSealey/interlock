import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import {
    userAPI,
    CreateUserRequest,
} from '@/lib/api'

export const userQueryKeys = {
    all: ['user'] as const,
    lists: () => [...userQueryKeys.all, 'list'] as const,
    details: (user_name: string) => [...userQueryKeys.all, 'detail', user_name] as const,
    credentials: (user_name: string) => [...userQueryKeys.details(user_name), 'credentials'] as const,
    partners: (user_name: string) => [...userQueryKeys.details(user_name), 'partners'] as const,
}

export function useUsers() {
    return useQuery({
        queryKey: userQueryKeys.lists(),
        queryFn: async () => {
            const { data } = await userAPI.getUsers()
            return data
        },
        staleTime: 30000,
    })
}

export function useUser(user_name: string) {
    return useQuery({
        queryKey: userQueryKeys.details(user_name),
        queryFn: async () => {
            const { data } = await userAPI.getUser(user_name)
            return data
        },
    })
}

export function useUserCredentials(user_name: string) {
    return useQuery({
        queryKey: userQueryKeys.credentials(user_name),
        queryFn: async () => {
            const { data } = await userAPI.getCredentials(user_name)
            return data
        },
        enabled: !!user_name,
    })
}

export function useUserPartners(user_name: string) {
    return useQuery({
        queryKey: userQueryKeys.partners(user_name),
        queryFn: async () => {
            const { data } = await userAPI.getPartners(user_name)
            return data
        },
        enabled: !!user_name,
    })
}

export function useSCIMHealth() {
    return useQuery({
        queryKey: ['scim-health'],
        queryFn: async () => {
            const { data } = await userAPI.getSCIMHealth()
            return data
        },
        refetchInterval: 60000, // Refresh every minute
    })
}

export function useSCIMActivity() {
    return useQuery({
        queryKey: ['scim-activity'],
        queryFn: async () => {
            const { data } = await userAPI.getSCIMActivity()
            return data
        },
        refetchInterval: 30000, // Sync feed every 30s
    })
}

export function useSCIMStatus() {
    return useQuery({
        queryKey: ['scim-status'],
        queryFn: async () => {
            const { data } = await userAPI.getSCIMStatus()
            return data
        },
        staleTime: 300000, // Check once every 5 minutes - rarely changes
    })
}

export function useSCIMSummary() {
    return useQuery({
        queryKey: ['scim-summary'],
        queryFn: async () => {
            const { data } = await userAPI.getSCIMSummary()
            return data
        },
        refetchInterval: 60000, // Unified check every minute
        staleTime: 30000,       // Data stays fresh for 30s
    })
}

export function useCreateUser() {
    const queryClient = useQueryClient()
    return useMutation({
        mutationFn: async (request: CreateUserRequest) => {
            const { data } = await userAPI.createUser(request)
            return data
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: userQueryKeys.lists() })
        },
    })
}

export function useDisableUser() {
    const queryClient = useQueryClient()
    return useMutation({
        mutationFn: async (user_name: string) => {
            const { data } = await userAPI.disableUser(user_name)
            return data
        },
        onSuccess: (_, user_name) => {
            queryClient.invalidateQueries({ queryKey: userQueryKeys.lists() })
            queryClient.invalidateQueries({ queryKey: userQueryKeys.details(user_name) })
        },
    })
}

export function useRotateCredential() {
    const queryClient = useQueryClient()
    return useMutation({
        mutationFn: async ({ user_name, credential_id }: { user_name: string; credential_id: string }) => {
            const { data } = await userAPI.rotateCredential(user_name, credential_id)
            return data
        },
        onSuccess: (_, { user_name }) => {
            queryClient.invalidateQueries({ queryKey: userQueryKeys.credentials(user_name) })
        },
    })
}
