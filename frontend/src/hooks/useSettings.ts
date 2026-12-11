import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { settingsQueryKeys } from '@/api/query-keys'
import type { AppSettings } from '@/services/SettingsService'

export function useSettings() {
  const { settingsService } = useServices()
  return useQuery<AppSettings>({
  queryKey: settingsQueryKeys.all,
  queryFn: () => settingsService.getSettings(),
  staleTime: 300000, // Settings rarely change, keep for 5 mins
  })
}

export function usePagesConfig() {
  const { settingsService } = useServices()
  return useQuery({
  queryKey: settingsQueryKeys.config(),
  queryFn: () => settingsService.getConfig(),
  staleTime: 300000, // Config is very stable
  })
}

export function useUpdatePageSetting() {
  const { settingsService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: ({ pageId, visible }: { pageId: string; visible: boolean; tabs?: Record<string, boolean> }) =>
      settingsService.updatePageSetting(pageId, visible),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: settingsQueryKeys.all })
  },
  })
}

export function useSaveBatchSettings() {
  const { settingsService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: (settings: Record<string, any>) => settingsService.saveBatchSettings(settings),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: settingsQueryKeys.all })
  },
  })
}

export function useShowAllPages() {
  const { settingsService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
  mutationFn: () => settingsService.showAllPages(),
  onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: settingsQueryKeys.all })
  },
  })
}
