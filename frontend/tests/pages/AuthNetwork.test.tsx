import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import AuthNetwork from '@/pages/AuthNetwork'

// A smoke test: catches the page failing to render at all (e.g. a broken
// import among its eight tab components). Behavior within a given tab is
// covered by that tab's own component-level tests under
// frontend/tests/components/auth-network/.
vi.mock('@/hooks/useSettings', () => ({ useSettings: () => ({ data: undefined }) }))
vi.mock('@/hooks/useProvider', () => ({ useProviderName: () => 'Snowflake' }))
vi.mock('@/hooks/useAuthNetwork', () => ({
  useNetworkPolicies: () => ({ data: [], isLoading: false, error: null }),
  useAuthPolicies: () => ({ data: [], isLoading: false, error: null }),
  useCreateNetworkPolicy: () => ({ mutate: vi.fn(), isPending: false, isSuccess: false, isError: false }),
  useDeleteNetworkPolicy: () => ({ mutate: vi.fn(), isPending: false }),
  useCreateAuthPolicy: () => ({ mutate: vi.fn(), isPending: false, isSuccess: false, isError: false }),
  useDeleteAuthPolicy: () => ({ mutate: vi.fn(), isPending: false }),
  useIdentities: () => ({ data: [], isLoading: false, error: null }),
  useRemediateIdentity: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useNetworkTopology: () => ({ data: [], isLoading: false, error: null }),
  usePurgeStaleIp: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useAuditEvents: () => ({ data: [], isLoading: false, error: null }),
  useExportAudit: () => ({ mutate: vi.fn(), isPending: false, isSuccess: false, isError: false, data: undefined }),
  useServicePrincipals: () => ({ data: [], isLoading: false, error: null }),
  useRegisterServicePrincipal: () => ({ mutate: vi.fn(), isPending: false, isError: false }),
  useRotateKeyPair: () => ({ mutate: vi.fn(), isPending: false, isSuccess: false, isError: false }),
  useSessions: () => ({ data: [], isLoading: false, error: null }),
  useKillSession: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useCompliancePosture: () => ({ data: [], isLoading: false, error: null }),
  useGenerateEvidencePack: () => ({ mutate: vi.fn(), isPending: false, isSuccess: false, isError: false, data: undefined }),
}))

describe('AuthNetwork page', () => {
  it('renders the tab shell with no crash', () => {
    render(<AuthNetwork />)
    expect(screen.getByText('Auth & Network Security')).toBeInTheDocument()
    expect(screen.getByText('Network Explorer')).toBeInTheDocument()
    expect(screen.getByText('Service Principal')).toBeInTheDocument()
    expect(screen.getByText('Session & Token Security')).toBeInTheDocument()
  })
})
