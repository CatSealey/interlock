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
    })
}

export function usePagesConfig() {
    return useQuery({
        queryKey: [...settingsQueryKeys.all, 'config'],
        queryFn: async () => {
            const { data } = await settingsAPI.getConfig()
            return data
        },
    })
}

export function useUpdatePageSetting() {
    const queryClient = useQueryClient()
    return useMutation({
        mutationFn: async ({ pageId, visible }: { pageId: string; visible: boolean }) => {
            const { data } = await settingsAPI.updatePageSetting(pageId, visible)
            return data
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: settingsQueryKeys.all })
        },
    })
}
