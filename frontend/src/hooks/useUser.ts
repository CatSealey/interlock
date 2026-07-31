import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { userQueryKeys } from '@/api/query-keys'
import type { CreateUserRequest } from '@/types/user'

export function useUsers() {
  const { userService } = useServices()
  return useQuery({
  queryKey: userQueryKeys.lists(),
  queryFn: () => userService.getUsers(),
  staleTime: 60000, // Keep list for 1 minute
  })
}

export function useUser(user_name: string) {
  const { userService } = useServices()
  return useQuery({
  queryKey: userQueryKeys.details(user_name),
  queryFn: () => userService.getUser(user_name),
  })
}

export function useUserCredentials(user_name: string) {
  const { userService } = useServices()
  return useQuery({
  queryKey: userQueryKeys.credentials(user_name),
  queryFn: () => userService.getCredentials(user_name),
  enabled: !!user_name,
  })
}

export function useUserPartners(user_name: string) {
  const { userService } = useServices()
  return useQuery({
  queryKey: userQueryKeys.partners(user_name),
  queryFn: () => userService.getPartners(user_name),
  enabled: !!user_name,
  })
}

export function useSCIMHealth() {
  const { userService } = useServices()
  return useQuery({
  queryKey: userQueryKeys.scim.health,
  queryFn: () => userService.getSCIMHealth(),
  staleTime: 60000,
  })
}

export function useSCIMActivity() {
  const { userService } = useServices()
  return useQuery({
  queryKey: userQueryKeys.scim.activity,
  queryFn: () => userService.getSCIMActivity(),
  staleTime: 30000,
  })
}

export function useSCIMStatus() {
  const { userService } = useServices()
  return useQuery({
  queryKey: userQueryKeys.scim.status,
  queryFn: () => userService.getSCIMStatus(),
  staleTime: 300000, // Check once every 5 minutes - rarely changes
  })
}

export function useSCIMSummary() {
  const { userService } = useServices()
  return useQuery({
  queryKey: userQueryKeys.scim.summary,
  queryFn: () => userService.getSCIMSummary(),
  staleTime: 300000,           // 5 minutes (rarely changes)
  gcTime: 600000,              // Keep in cache for 10 minutes
  refetchOnWindowFocus: false, // Don't refetch on tab switch
  refetchOnMount: false,       // Don't refetch on component remount
  })
}

export function useCreateUser() {
  const { userService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: (request: CreateUserRequest) => userService.createUser(request),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: userQueryKeys.lists() })
  },
  })
}

export function useDisableUser() {
  const { userService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: (user_name: string) => userService.disableUser(user_name),
  onSuccess: (_, user_name) => {
      queryClient.invalidateQueries({ queryKey: userQueryKeys.lists() })
      queryClient.invalidateQueries({ queryKey: userQueryKeys.details(user_name) })
  },
  })
}

export function useRotateCredential() {
  const { userService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: ({ user_name, credential_id }: { user_name: string; credential_id: string }) =>
      userService.rotateCredential(user_name, credential_id),
  onSuccess: (_, { user_name }) => {
      queryClient.invalidateQueries({ queryKey: userQueryKeys.credentials(user_name) })
  },
  })
}
