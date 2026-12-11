import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { authNetworkQueryKeys } from '@/api/query-keys'
import type {
  CreateNetworkPolicyRequest,
  CreateAuthPolicyRequest,
  RemediateIdentityRequest,
  PurgeStaleIPRequest,
  ExportAuditRequest,
  RegisterServicePrincipalRequest,
  RotateKeyPairRequest,
  GenerateEvidencePackRequest,
} from '@/types/auth-network'

export function useNetworkPolicies() {
  const { authNetworkService } = useServices()
  return useQuery({
    queryKey: authNetworkQueryKeys.networkPolicies(),
    queryFn: () => authNetworkService.getNetworkPolicies(),
    staleTime: 60000,
  })
}

export function useAuthPolicies() {
  const { authNetworkService } = useServices()
  return useQuery({
    queryKey: authNetworkQueryKeys.authPolicies(),
    queryFn: () => authNetworkService.getAuthPolicies(),
    staleTime: 60000,
  })
}

export function useCreateNetworkPolicy() {
  const { authNetworkService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (request: CreateNetworkPolicyRequest) => authNetworkService.createNetworkPolicy(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: authNetworkQueryKeys.networkPolicies() })
    },
  })
}

export function useDeleteNetworkPolicy() {
  const { authNetworkService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (policyId: string) => authNetworkService.deleteNetworkPolicy(policyId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: authNetworkQueryKeys.networkPolicies() })
    },
  })
}

export function useCreateAuthPolicy() {
  const { authNetworkService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (request: CreateAuthPolicyRequest) => authNetworkService.createAuthPolicy(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: authNetworkQueryKeys.authPolicies() })
    },
  })
}

export function useDeleteAuthPolicy() {
  const { authNetworkService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (policyId: string) => authNetworkService.deleteAuthPolicy(policyId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: authNetworkQueryKeys.authPolicies() })
    },
  })
}

export function useIdentities() {
  const { authNetworkService } = useServices()
  return useQuery({
    queryKey: authNetworkQueryKeys.identities(),
    queryFn: () => authNetworkService.getIdentities(),
    staleTime: 60000,
  })
}

export function useRemediateIdentity() {
  const { authNetworkService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ userName, request }: { userName: string; request: RemediateIdentityRequest }) =>
      authNetworkService.remediateIdentity(userName, request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: authNetworkQueryKeys.identities() })
    },
  })
}

export function useNetworkTopology() {
  const { authNetworkService } = useServices()
  return useQuery({
    queryKey: authNetworkQueryKeys.networkTopology(),
    queryFn: () => authNetworkService.getNetworkTopology(),
    staleTime: 60000,
  })
}

export function usePurgeStaleIp() {
  const { authNetworkService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ cidr, request }: { cidr: string; request: PurgeStaleIPRequest }) =>
      authNetworkService.purgeStaleIp(cidr, request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: authNetworkQueryKeys.networkTopology() })
    },
  })
}

export function useAuditEvents(hours = 24) {
  const { authNetworkService } = useServices()
  return useQuery({
    queryKey: authNetworkQueryKeys.auditEvents(hours),
    queryFn: () => authNetworkService.getAuditEvents(hours),
    staleTime: 30000,
  })
}

export function useExportAudit() {
  const { authNetworkService } = useServices()
  return useMutation({
    mutationFn: (request: ExportAuditRequest) => authNetworkService.exportAudit(request),
  })
}

export function useServicePrincipals() {
  const { authNetworkService } = useServices()
  return useQuery({
    queryKey: authNetworkQueryKeys.servicePrincipals(),
    queryFn: () => authNetworkService.getServicePrincipals(),
    staleTime: 60000,
  })
}

export function useRegisterServicePrincipal() {
  const { authNetworkService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (request: RegisterServicePrincipalRequest) => authNetworkService.registerServicePrincipal(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: authNetworkQueryKeys.servicePrincipals() })
    },
  })
}

export function useRotateKeyPair() {
  const { authNetworkService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ accountId, request }: { accountId: string; request: RotateKeyPairRequest }) =>
      authNetworkService.rotateKeyPair(accountId, request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: authNetworkQueryKeys.servicePrincipals() })
    },
  })
}

export function useSessions() {
  const { authNetworkService } = useServices()
  return useQuery({
    queryKey: authNetworkQueryKeys.sessions(),
    queryFn: () => authNetworkService.getSessions(),
    staleTime: 15000,
  })
}

export function useKillSession() {
  const { authNetworkService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (sessionId: string) => authNetworkService.killSession(sessionId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: authNetworkQueryKeys.sessions() })
    },
  })
}

export function useCompliancePosture() {
  const { authNetworkService } = useServices()
  return useQuery({
    queryKey: authNetworkQueryKeys.compliancePosture(),
    queryFn: () => authNetworkService.getCompliancePosture(),
    staleTime: 60000,
  })
}

export function useGenerateEvidencePack() {
  const { authNetworkService } = useServices()
  return useMutation({
    mutationFn: (request: GenerateEvidencePackRequest) => authNetworkService.generateEvidencePack(request),
  })
}
