import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { clsQueryKeys } from '@/api/query-keys/cls'

export function useCLSPolicies() {
    const { clsService } = useServices()
    return useQuery({
        queryKey: clsQueryKeys.policies(),
        queryFn: () => clsService.getPolicies(),
        staleTime: 60000,
    })
}

export function useCreateCLSPolicy() {
    const { clsService } = useServices()
    const queryClient = useQueryClient()
    return useMutation({
        mutationFn: (request: { table_name: string; policy_name: string; description?: string }) => clsService.createPolicy(request),
        onSuccess: () => queryClient.invalidateQueries({ queryKey: clsQueryKeys.policies() }),
    })
}

export function useCLSMutations() {
    const { clsService } = useServices()
    const queryClient = useQueryClient()
    const invalidate = () => queryClient.invalidateQueries({ queryKey: clsQueryKeys.policies() })
    const addColumn = useMutation({ mutationFn: ({ policyId, request }: { policyId: string; request: Parameters<typeof clsService.addColumn>[1] }) => clsService.addColumn(policyId, request), onSuccess: invalidate })
    const createMaskingRule = useMutation({ mutationFn: ({ policyId, request }: { policyId: string; request: Parameters<typeof clsService.createMaskingRule>[1] }) => clsService.createMaskingRule(policyId, request), onSuccess: invalidate })
    return { addColumn, createMaskingRule }
}
