import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { SensitivityLabelsTab } from '@/components/data-governance/SensitivityLabelsTab'

const apply = vi.fn()
vi.mock('@/hooks/useDataGovernance', () => ({
  useGovernanceSummary: () => ({
    data: {
      total_assets: 4,
      classification_coverage: [
        { level: 'PUBLIC', assets: 3, coverage_pct: 75 },
        { level: 'INTERNAL', assets: 1, coverage_pct: 25 },
        { level: 'CONFIDENTIAL', assets: 0, coverage_pct: 0 },
        { level: 'RESTRICTED', assets: 0, coverage_pct: 0 },
      ],
    },
    isLoading: false, error: null,
  }),
  useClassifications: () => ({ data: [], isLoading: false, error: null }),
  useDataAssets: () => ({
    data: [{ asset_id: 'A1', asset_name: 'CUSTOMERS', classification: 'PUBLIC' }], isLoading: false, error: null,
  }),
  useApplyLabel: () => ({ mutate: apply, isPending: false, error: null, isSuccess: false }),
  useCreateClassification: () => ({ mutate: vi.fn(), isPending: false, error: null }),
}))

describe('SensitivityLabelsTab', () => {
  it('shows real coverage and applies a label', () => {
    render(<SensitivityLabelsTab />)
    expect(screen.getByText('75%')).toBeInTheDocument()
    expect(screen.getByText(/No classification definitions yet/)).toBeInTheDocument()
    fireEvent.change(screen.getByLabelText('Asset to label'), { target: { value: 'A1' } })
    fireEvent.change(screen.getByLabelText('Sensitivity level'), { target: { value: 'INTERNAL' } })
    fireEvent.click(screen.getByText('Apply Label'))
    expect(apply).toHaveBeenCalledWith({ assetId: 'A1', request: { classification: 'INTERNAL', steward_email: undefined } })
  })
})
