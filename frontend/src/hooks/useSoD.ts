import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { sodAPI } from '@/lib/api'
import type { SoDConstraint } from '@/types/sod'

export const sodQueryKeys = {
    all: ['sod'] as const,
    constraints: () => [...sodQueryKeys.all, 'constraints'] as const,
    violations: () => [...sodQueryKeys.all, 'violations'] as const,
}

export function useSoDConstraints() {
    return useQuery({
        queryKey: sodQueryKeys.constraints(),
        queryFn: async () => {
            const { data } = await sodAPI.getConstraints()
            return data
        },
        staleTime: 300000, // 5 minutes
        gcTime: 600000,    // 10 minutes
        refetchOnWindowFocus: false,
    })
}

export function useSoDViolations() {
    return useQuery({
        queryKey: sodQueryKeys.violations(),
        queryFn: async () => {
            const { data } = await sodAPI.getViolations()
            return data
        },
        staleTime: 60000, // 1 minute fresh for violations as they might be caught during scan
        refetchOnWindowFocus: false,
    })
}

export function useCreateSoDConstraint() {
    const queryClient = useQueryClient()
    return useMutation({
        mutationFn: async (data: Partial<SoDConstraint>) => {
            const resp = await sodAPI.createConstraint(data)
            return resp.data
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: sodQueryKeys.constraints() })
        },
    })
}

export function useDeleteSoDConstraint() {
    const queryClient = useQueryClient()
    return useMutation({
        mutationFn: async (name: string) => {
            const resp = await sodAPI.deleteConstraint(name)
            return resp.data
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: sodQueryKeys.constraints() })
        },
    })
}

export function useResolveSoDViolation() {
    const queryClient = useQueryClient()
    return useMutation({
        mutationFn: async (data: { violation_id: string; resolution_notes: string }) => {
            const resp = await sodAPI.resolveViolation(data)
            return resp.data
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: sodQueryKeys.violations() })
        },
    })
}
