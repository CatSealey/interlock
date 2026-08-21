import { useQuery } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'

export function useSecurityDashboard() {
    const { securityGovernanceService } = useServices()
    return useQuery({
        queryKey: ['security-dashboard'],
        queryFn: () => securityGovernanceService.getDashboard(),
        staleTime: 60000,
    })
}
