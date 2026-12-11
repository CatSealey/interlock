import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { DryRunSandbox } from '@/components/fgac/row-access-policies/DryRunSandbox'

const previewMutate = vi.fn()

vi.mock('@/hooks/useRLS', () => ({
  useRLSPolicies: () => ({
    data: [{ policy_name: 'REGION_RLS', table_name: 'ORDERS', policy_type: 'ROW_ACCESS', expression: "REGION = 'US'", is_enabled: true }],
    isLoading: false,
    error: null,
    refetch: vi.fn(),
  }),
}))
vi.mock('@/hooks/useSecurityGovernance', () => ({
  useSecurityGovernance: () => ({
    previewPolicy: {
      mutate: previewMutate,
      isPending: false,
      isError: false,
      data: {
        sample_rows: [{ REGION: 'US' }, { REGION: 'EU' }],
        visible_rows: [{ REGION: 'US' }],
        diff: { total_rows: 2, visible_rows: 1, filtered_rows: 1, filtered_percentage: 50 },
        expression_supported: true,
      },
    },
  }),
}))

describe('DryRunSandbox', () => {
  it('previews the selected policy against real sampled data', () => {
    render(<DryRunSandbox />)
    fireEvent.change(screen.getByRole('combobox'), { target: { value: 'REGION_RLS' } })
    fireEvent.click(screen.getByRole('button', { name: 'Preview' }))
    expect(previewMutate).toHaveBeenCalledWith({ policyName: 'REGION_RLS' })
    expect(screen.getByText(/Before \(2 sample rows\)/)).toBeInTheDocument()
    expect(screen.getByText(/After \(1 visible\)/)).toBeInTheDocument()
    expect(screen.getAllByText('US').length).toBeGreaterThan(0)
  })
})
