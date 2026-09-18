import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { serviceAccountQueryKeys } from '@/api/query-keys'
import type { ServiceAccountRegistrationPayload } from '@/types/user-governance'

export function useServiceAccountInventory(lookbackDays = 30) {
  const { serviceAccountService } = useServices()
  return useQuery({
    queryKey: serviceAccountQueryKeys.inventory(lookbackDays),
    queryFn: () => serviceAccountService.getInventory(lookbackDays),
    staleTime: 60000,
  })
}

export function useServiceAccountSummary(lookbackDays = 30) {
  const { serviceAccountService } = useServices()
  return useQuery({
    queryKey: serviceAccountQueryKeys.summary(lookbackDays),
    queryFn: () => serviceAccountService.getSummary(lookbackDays),
    staleTime: 60000,
  })
}

export function useServiceAccountCostAttribution(lookbackDays = 30) {
  const { serviceAccountService } = useServices()
  return useQuery({
    queryKey: serviceAccountQueryKeys.costAttribution(lookbackDays),
    queryFn: () => serviceAccountService.getCostAttribution(lookbackDays),
    staleTime: 300000, // Usage data lands on an hourly latency anyway
  })
}

export function useRegisterServiceAccount() {
  const { serviceAccountService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (payload: ServiceAccountRegistrationPayload) =>
      serviceAccountService.registerAccount(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: serviceAccountQueryKeys.all })
    },
  })
}

export function useReassignServiceAccountOwner() {
  const { serviceAccountService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({
      accountName,
      applicationOwner,
      businessUnit,
    }: {
      accountName: string
      applicationOwner: string
      businessUnit?: string
    }) => serviceAccountService.reassignOwner(accountName, applicationOwner, businessUnit),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: serviceAccountQueryKeys.all })
    },
  })
}

export function useServiceAccountRemediationPlan() {
  const { serviceAccountService } = useServices()
  return useMutation({
    mutationFn: ({ accountName, publicKey }: { accountName: string; publicKey?: string }) =>
      serviceAccountService.getRemediationPlan(accountName, publicKey),
  })
}

export function useEnforceServiceAccountPolicies() {
  const { serviceAccountService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ accountName, publicKey }: { accountName: string; publicKey?: string }) =>
      serviceAccountService.enforcePolicies(accountName, publicKey),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: serviceAccountQueryKeys.all })
    },
  })
}

export function useBlockBrowserLogins() {
  const { serviceAccountService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (accountName: string) => serviceAccountService.blockBrowserLogins(accountName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: serviceAccountQueryKeys.all })
    },
  })
}
