import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { settingsAPI } from '@/lib/api'

export const settingsQueryKeys = {
    all: ['settings'] as const,
}

export function useSettings() {
    return useQuery({
        queryKey: settingsQueryKeys.all,
        queryFn: async () => {
            const { data } = await settingsAPI.getSettings()
            return data
        },
        staleTime: 300000, // Settings rarely change, keep for 5 mins
    })
}

export function usePagesConfig() {
    return useQuery({
        queryKey: [...settingsQueryKeys.all, 'config'],
        queryFn: async () => {
            const { data } = await settingsAPI.getConfig()
            return data
        },
        staleTime: 300000, // Config is very stable
    })
}

export function useUpdatePageSetting() {
    const queryClient = useQueryClient()
    return useMutation({
        mutationFn: async ({ pageId, visible, tabs }: { pageId: string; visible: boolean; tabs?: Record<string, boolean> }) => {
            const { data } = await settingsAPI.updatePageSetting(pageId, visible)
            return data
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: settingsQueryKeys.all })
        },
    })
}

export function useSaveBatchSettings() {
    const queryClient = useQueryClient()
    return useMutation({
        mutationFn: async (settings: Record<string, any>) => {
            const { data } = await settingsAPI.saveBatchSettings(settings)
            return data
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: settingsQueryKeys.all })
        },
    })
}

export function useShowAllPages() {
    const queryClient = useQueryClient()
    return useMutation({
        mutationFn: async () => {
            const { data } = await settingsAPI.showAllPages()
            return data
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: settingsQueryKeys.all })
        },
    })
}
