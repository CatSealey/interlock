import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { sodQueryKeys } from '@/api/query-keys'
import type { SoDConstraint } from '@/types/sod'

export function useSoDConstraints() {
  const { sodService } = useServices()
  return useQuery({
  queryKey: sodQueryKeys.constraints(),
  queryFn: () => sodService.getConstraints(),
  staleTime: 300000, // 5 minutes
  gcTime: 600000,    // 10 minutes
  refetchOnWindowFocus: false,
  })
}

export function useSoDViolations() {
  const { sodService } = useServices()
  return useQuery({
  queryKey: sodQueryKeys.violations(),
  queryFn: () => sodService.getViolations(),
  staleTime: 60000, // 1 minute fresh for violations as they might be caught during scan
  refetchOnWindowFocus: false,
  })
}

export function useCreateSoDConstraint() {
  const { sodService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: (data: Partial<SoDConstraint>) => sodService.createConstraint(data),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: sodQueryKeys.constraints() })
  },
  })
}

export function useDeleteSoDConstraint() {
  const { sodService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: (name: string) => sodService.deleteConstraint(name),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: sodQueryKeys.constraints() })
  },
  })
}

export function useResolveSoDViolation() {
  const { sodService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: (data: { violation_id: string; resolution_notes: string }) =>
      sodService.resolveViolation(data),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: sodQueryKeys.violations() })
  },
  })
}

export function useScanSoDViolations() {
  const { sodService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: () => sodService.scanViolations(),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: sodQueryKeys.violations() })
  },
  })
}
