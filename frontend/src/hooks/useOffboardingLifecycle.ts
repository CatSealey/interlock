import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { offboardingQueryKeys } from '@/api/query-keys'
import type { OpenCasePayload } from '@/types/user-governance'

export function useOffboardingQueue() {
  const { offboardingLifecycleService } = useServices()
  return useQuery({
    queryKey: offboardingQueryKeys.queue(),
    queryFn: () => offboardingLifecycleService.getQueue(),
    staleTime: 30000,
  })
}

export function useOffboardingCase(userName: string) {
  const { offboardingLifecycleService } = useServices()
  return useQuery({
    queryKey: offboardingQueryKeys.case(userName),
    queryFn: () => offboardingLifecycleService.getCase(userName),
    enabled: !!userName,
    retry: false, // A missing case is an expected state, not a transient error
  })
}

export function useOwnedObjects(userName: string) {
  const { offboardingLifecycleService } = useServices()
  return useQuery({
    queryKey: offboardingQueryKeys.ownedObjects(userName),
    queryFn: () => offboardingLifecycleService.getOwnedObjects(userName),
    enabled: !!userName,
    staleTime: 60000,
  })
}

export function useOffboardingStepPlan(userName: string, stepId: string, enabled = true) {
  const { offboardingLifecycleService } = useServices()
  return useQuery({
    queryKey: offboardingQueryKeys.stepPlan(userName, stepId),
    queryFn: () => offboardingLifecycleService.getStepPlan(userName, stepId),
    enabled: enabled && !!userName && !!stepId,
    retry: false,
  })
}

export function useOffboardingCertificate(userName: string, enabled = false) {
  const { offboardingLifecycleService } = useServices()
  return useQuery({
    queryKey: offboardingQueryKeys.certificate(userName),
    queryFn: () => offboardingLifecycleService.getCertificate(userName),
    enabled: enabled && !!userName,
    retry: false,
  })
}

export function useOpenOffboardingCase() {
  const { offboardingLifecycleService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: OpenCasePayload) => offboardingLifecycleService.openCase(payload),
    onSuccess: (_data, payload) => {
      queryClient.invalidateQueries({ queryKey: offboardingQueryKeys.queue() })
      queryClient.invalidateQueries({
        queryKey: offboardingQueryKeys.case(payload.user_name),
      })
    },
  })
}

export function useSetReassignmentTarget() {
  const { offboardingLifecycleService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ userName, targetRole }: { userName: string; targetRole: string }) =>
      offboardingLifecycleService.setReassignmentTarget(userName, targetRole),
    onSuccess: (_data, { userName }) => {
      queryClient.invalidateQueries({ queryKey: offboardingQueryKeys.case(userName) })
    },
  })
}

export function useExecuteOffboardingStep() {
  const { offboardingLifecycleService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ userName, stepId }: { userName: string; stepId: string }) =>
      offboardingLifecycleService.executeStep(userName, stepId),
    onSuccess: (_data, { userName }) => {
      queryClient.invalidateQueries({ queryKey: offboardingQueryKeys.all })
      queryClient.invalidateQueries({ queryKey: offboardingQueryKeys.case(userName) })
      queryClient.invalidateQueries({ queryKey: ['user'] })
    },
  })
}

export function useExecuteOffboardingPipeline() {
  const { offboardingLifecycleService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (userName: string) => offboardingLifecycleService.executePipeline(userName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: offboardingQueryKeys.all })
      queryClient.invalidateQueries({ queryKey: ['user'] })
    },
  })
}
