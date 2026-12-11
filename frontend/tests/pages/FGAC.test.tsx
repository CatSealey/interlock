import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import FGAC from '@/pages/FGAC'

// A smoke test: catches the page failing to render at all (e.g. a broken
// import among its five tab components). Behavior within a given tab is
// covered by that tab's own component-level tests, not here - see
// frontend/tests/components/fgac/.
vi.mock('@/hooks/useSettings', () => ({ useSettings: () => ({ data: undefined }) }))
vi.mock('@/hooks/useProvider', () => ({ useProviderName: () => 'Snowflake' }))
vi.mock('@/hooks/useRLS', () => ({
  useRLSPolicies: () => ({ data: [], isLoading: false, error: null, refetch: vi.fn() }),
  useRLSStats: () => ({
    data: {
      total_tables: 0, protected_tables: 0, coverage_percentage: 0,
      masking_rules_count: 0, unprotected_tables: [],
    },
    isLoading: false, error: null, refetch: vi.fn(),
  }),
  useCreateRLSPolicy: () => ({ mutate: vi.fn(), isPending: false }),
  useRLSGovernance: () => ({ schemas: { data: {} }, createAssignment: { mutate: vi.fn(), isPending: false } }),
}))
vi.mock('@/hooks/useCLS', () => ({
  useCLSPolicies: () => ({ data: [], isLoading: false }),
  useCreateCLSPolicy: () => ({ mutate: vi.fn(), isPending: false }),
  useCLSMutations: () => ({ addColumn: { mutate: vi.fn(), isPending: false }, createMaskingRule: { mutate: vi.fn(), isPending: false } }),
}))
vi.mock('@/hooks/useSecurityDashboard', () => ({ useSecurityDashboard: () => ({ data: undefined }) }))
vi.mock('@/hooks/useDatabase', () => ({
  useManagedDatabases: () => ({ data: [] }),
  useSchemas: () => ({ data: [] }),
  useTables: () => ({ data: [] }),
  useColumns: () => ({ data: [] }),
  useDatabaseRoleNames: () => ({ data: [] }),
}))
vi.mock('@/hooks/useRBAC', () => ({ useRoles: () => ({ data: [] }) }))
vi.mock('@/hooks/useSecurityGovernance', () => ({
  useSecurityGovernance: () => ({
    taxonomy: { data: {} }, bindings: { data: [] }, reviews: { data: [] },
    bindTag: { mutate: vi.fn(), isPending: false }, decideReview: { mutate: vi.fn(), isPending: false },
    resolveConflict: { mutate: vi.fn(), isPending: false }, diff: { mutate: vi.fn(), isPending: false },
    previewPolicy: { mutate: vi.fn(), isPending: false, isError: false, data: undefined },
  }),
}))

describe('FGAC page', () => {
  it('renders the tab bar without crashing', () => {
    render(<FGAC />)
    expect(screen.getByText('Row Access Policies (RLS)')).toBeInTheDocument()
    expect(screen.getByText('Column-Level Security (CLS)')).toBeInTheDocument()
  })
})
