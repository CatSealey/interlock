import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import FGAC from './FGAC'

const dryRunMutate = vi.fn()

vi.mock('../hooks/useSettings', () => ({ useSettings: () => ({ data: undefined }) }))
vi.mock('../hooks/useProvider', () => ({ useProviderName: () => 'Snowflake' }))
vi.mock('../hooks/useRLS', () => ({
  useRLSPolicies: () => ({ data: [], isLoading: false, error: null, refetch: vi.fn() }),
  useRLSStats: () => ({ data: { total_tables: 0, protected_tables: 0, coverage_percentage: 0, masking_rules_count: 0, unprotected_tables: [] }, isLoading: false, error: null, refetch: vi.fn() }),
  useCreateRLSPolicy: () => ({ mutate: vi.fn(), isPending: false }),
  useRLSGovernance: () => ({ schemas: { data: {} }, createAssignment: { mutate: vi.fn(), isPending: false } }),
}))
vi.mock('../hooks/useCLS', () => ({
  useCLSPolicies: () => ({ data: [], isLoading: false }),
  useCreateCLSPolicy: () => ({ mutate: vi.fn(), isPending: false }),
  useCLSMutations: () => ({ addColumn: { mutate: vi.fn(), isPending: false }, createMaskingRule: { mutate: vi.fn(), isPending: false } }),
}))
vi.mock('../hooks/useSecurityDashboard', () => ({ useSecurityDashboard: () => ({ data: undefined }) }))
vi.mock('../hooks/useDatabase', () => ({
  useManagedDatabases: () => ({ data: [] }),
  useSchemas: () => ({ data: [] }),
  useTables: () => ({ data: [] }),
  useColumns: () => ({ data: [] }),
  useDatabaseRoleNames: () => ({ data: [] }),
}))
vi.mock('../hooks/useRBAC', () => ({ useRoles: () => ({ data: [] }) }))
vi.mock('../hooks/useSecurityGovernance', () => ({
  useSecurityGovernance: () => ({
    taxonomy: { data: {} }, bindings: { data: [] }, reviews: { data: [] },
    bindTag: { mutate: vi.fn(), isPending: false }, decideReview: { mutate: vi.fn(), isPending: false },
    resolveConflict: { mutate: vi.fn(), isPending: false }, diff: { mutate: vi.fn(), isPending: false },
    dryRun: { mutate: dryRunMutate, isPending: false, data: { visible_rows: [{ REGION: 'US' }], diff: { total_rows: 1, visible_rows: 1, filtered_rows: 0, filtered_percentage: 0 } } },
  }),
}))

describe('RLS View As sandbox', () => {
  it('submits the dry-run request and renders persona rows', () => {
    render(<FGAC />)
    fireEvent.change(screen.getByPlaceholderText('[{"REGION":"US"},{"REGION":"EU"}]'), { target: { value: '[{"REGION":"US"}]' } })
    fireEvent.change(screen.getByPlaceholderText("REGION = 'US'"), { target: { value: "REGION = 'US'" } })
    fireEvent.click(screen.getByRole('button', { name: 'Run as persona' }))
    expect(dryRunMutate).toHaveBeenCalled()
    expect(screen.getByText(/persona rows/i)).toBeInTheDocument()
    expect(screen.getAllByText(/US/).length).toBeGreaterThan(0)
  })
})
