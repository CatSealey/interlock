import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import type { SqlPreviewType } from '@/services/SecurityGovernanceService'

const keys = {
    taxonomy: ['security-taxonomy'] as const,
    bindings: ['security-bindings'] as const,
    reviews: ['security-reviews'] as const,
}

export function useSecurityGovernance() {
    const { securityGovernanceService } = useServices()
    const queryClient = useQueryClient()
    const taxonomy = useQuery({ queryKey: keys.taxonomy, queryFn: () => securityGovernanceService.getTaxonomy(), staleTime: 300000 })
    const bindings = useQuery({ queryKey: keys.bindings, queryFn: () => securityGovernanceService.getBindings(), staleTime: 60000 })
    const reviews = useQuery({ queryKey: keys.reviews, queryFn: () => securityGovernanceService.getReviews(), staleTime: 60000 })
    const bindTag = useMutation({
        mutationFn: securityGovernanceService.bindTag.bind(securityGovernanceService),
        onSuccess: () => queryClient.invalidateQueries({ queryKey: keys.bindings }),
    })
    const decideReview = useMutation({
        mutationFn: ({ reviewId, request }: { reviewId: string; request: { approved: boolean; actor: string; comment?: string } }) => securityGovernanceService.decideReview(reviewId, request),
        onSuccess: () => queryClient.invalidateQueries({ queryKey: keys.reviews }),
    })
    const resolveConflict = useMutation({ mutationFn: securityGovernanceService.resolveConflict.bind(securityGovernanceService) })
    const diff = useMutation({ mutationFn: securityGovernanceService.getDiff.bind(securityGovernanceService) })
    const previewPolicy = useMutation({
        mutationFn: ({ policyName, limit }: { policyName: string; limit?: number }) => securityGovernanceService.previewPolicy(policyName, limit),
    })
    const sqlPreview = useMutation({ mutationFn: (type: SqlPreviewType) => securityGovernanceService.getSqlPreview(type) })
    const removeLineageTag = useMutation({ mutationFn: securityGovernanceService.removeLineageTag.bind(securityGovernanceService), onSuccess: () => queryClient.invalidateQueries({ queryKey: keys.bindings }) })
    return { taxonomy, bindings, reviews, bindTag, decideReview, resolveConflict, diff, previewPolicy, sqlPreview, removeLineageTag }
}
