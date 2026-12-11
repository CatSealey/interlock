import { useQuery } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { setupQueryKeys } from '@/api/query-keys'
import { DEFAULT_PROVIDER_DISPLAY_NAME } from '@/types/provider'

/**
 * Display name of the database provider the backend is configured for.
 *
 * Falls back to the default while loading or if the request fails, so copy
 * never renders blank.
 */
export function useProviderName(): string {
  const { setupService } = useServices()
  const { data } = useQuery({
    queryKey: setupQueryKeys.environment(),
    queryFn: () => setupService.getEnvironment(),
    // The provider cannot change without a backend restart
    staleTime: Infinity,
    retry: false,
  })
  return data?.provider?.display_name || DEFAULT_PROVIDER_DISPLAY_NAME
}
