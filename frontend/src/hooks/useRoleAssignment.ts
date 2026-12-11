import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { roleAssignmentQueryKeys } from '@/api/query-keys'
import type {
  ApproverRole,
  ExceptionRequestPayload,
  RoleAssignmentPayload,
} from '@/types/user-governance'

export function useSoDScreening(userName: string, proposedRole: string) {
  const { roleAssignmentService } = useServices()
  return useQuery({
    queryKey: roleAssignmentQueryKeys.screening(userName, proposedRole),
    queryFn: () => roleAssignmentService.screen(userName, proposedRole),
    enabled: !!userName && !!proposedRole,
    staleTime: 15000,
  })
}

export function useTimeBoundAssignments(userName?: string) {
  const { roleAssignmentService } = useServices()
  return useQuery({
    queryKey: roleAssignmentQueryKeys.timeBound(userName),
    queryFn: () => roleAssignmentService.getTimeBoundAssignments(userName),
    staleTime: 60000,
  })
}

export function useSoDExceptions(userName?: string) {
  const { roleAssignmentService } = useServices()
  return useQuery({
    queryKey: roleAssignmentQueryKeys.exceptions(userName),
    queryFn: () => roleAssignmentService.getExceptions(userName),
    staleTime: 30000,
  })
}

export function useAssignRole() {
  const { roleAssignmentService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: RoleAssignmentPayload) => roleAssignmentService.assignRole(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: roleAssignmentQueryKeys.all })
      queryClient.invalidateQueries({ queryKey: ['rbac'] })
    },
  })
}

export function useRevokeExpiredAssignments() {
  const { roleAssignmentService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => roleAssignmentService.revokeExpired(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: roleAssignmentQueryKeys.all })
    },
  })
}

export function useRequestSoDException() {
  const { roleAssignmentService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: ExceptionRequestPayload) =>
      roleAssignmentService.requestException(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: roleAssignmentQueryKeys.all })
    },
  })
}

export function useApproveSoDException() {
  const { roleAssignmentService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({
      exceptionId,
      approver,
      approverRole,
    }: {
      exceptionId: string
      approver: string
      approverRole: ApproverRole
    }) => roleAssignmentService.approveException(exceptionId, approver, approverRole),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: roleAssignmentQueryKeys.all })
    },
  })
}

export function useRejectSoDException() {
  const { roleAssignmentService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({
      exceptionId,
      approver,
      reason,
    }: {
      exceptionId: string
      approver: string
      reason: string
    }) => roleAssignmentService.rejectException(exceptionId, approver, reason),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: roleAssignmentQueryKeys.all })
    },
  })
}
