import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { rbacAPI } from '@/lib/api'
import type {
  CreateRoleRequest,
  GrantRoleRequest,
  OffboardUserRequest,
  DeployTemplateRequest,
} from '@/types/rbac'

export const rbacQueryKeys = {
  all: ['rbac'] as const,
  roles: () => [...rbacQueryKeys.all, 'roles'] as const,
  roleHierarchy: () => [...rbacQueryKeys.all, 'hierarchy'] as const,
  reconciliationDrift: () => [...rbacQueryKeys.all, 'drift'] as const,
  templates: () => [...rbacQueryKeys.all, 'templates'] as const,
}

export function useRoles() {
  return useQuery({
    queryKey: rbacQueryKeys.roles(),
    queryFn: async () => {
      const { data } = await rbacAPI.getRoles()
      return data
    },
    staleTime: 300000,           // 5 minutes
    gcTime: 600000,              // 10 minutes
    refetchOnWindowFocus: false,
    refetchOnMount: false,
  })
}

export function useRoleHierarchy() {
  return useQuery({
    queryKey: rbacQueryKeys.roleHierarchy(),
    queryFn: async () => {
      const { data } = await rbacAPI.getRoleHierarchy()
      return data
    },
    staleTime: 60000,            // 1 minute fresh
    gcTime: 300000,             // 5 minutes
    refetchOnWindowFocus: false,
  })
}

export function useReconciliationDrift() {
  return useQuery({
    queryKey: rbacQueryKeys.reconciliationDrift(),
    queryFn: async () => {
      const { data } = await rbacAPI.getReconciliationDrift()
      return data
    },
    staleTime: 300000,           // 5 minutes
    gcTime: 600000,              // 10 minutes
    refetchOnWindowFocus: false,
  })
}

export function useTemplates() {
  return useQuery({
    queryKey: rbacQueryKeys.templates(),
    queryFn: async () => {
      const { data } = await rbacAPI.getTemplates()
      return data
    },
    staleTime: 60000,
  })
}

export function useCreateRole() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (request: CreateRoleRequest) => {
      const { data } = await rbacAPI.createRole(request)
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: rbacQueryKeys.roleHierarchy() })
    },
  })
}

export function useGrantRole() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (request: GrantRoleRequest) => {
      const { data } = await rbacAPI.grantRole(request)
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: rbacQueryKeys.roleHierarchy() })
      queryClient.invalidateQueries({ queryKey: rbacQueryKeys.reconciliationDrift() })
    },
  })
}

export function useOffboardUser() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (request: OffboardUserRequest) => {
      const { data } = await rbacAPI.offboardUser(request)
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: rbacQueryKeys.roleHierarchy() })
    },
  })
}

export function useDeployTemplate() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (request: DeployTemplateRequest) => {
      const { data } = await rbacAPI.deployTemplate(request)
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: rbacQueryKeys.roleHierarchy() })
      queryClient.invalidateQueries({ queryKey: rbacQueryKeys.reconciliationDrift() })
    },
  })
}
