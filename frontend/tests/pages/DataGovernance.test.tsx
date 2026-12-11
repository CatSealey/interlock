import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import DataGovernance from '@/pages/DataGovernance'

vi.mock('@/hooks/useSettings', () => ({ useSettings: () => ({ data: undefined }) }))
const q = { data: undefined, isLoading: false, error: null }
const m = { mutate: vi.fn(), isPending: false, error: null, isSuccess: false }
vi.mock('@/hooks/useDataGovernance', () => ({
  useGovernanceSummary: () => q,
  useDataAssets: () => ({ ...q, data: [] }),
  useLineageFlows: () => ({ ...q, data: [] }),
  useAssetLineage: () => q,
  useQualityMetrics: () => ({ ...q, data: [] }),
  useClassifications: () => ({ ...q, data: [] }),
  useRegisterAsset: () => m,
  useDeleteAsset: () => m,
  useApplyLabel: () => m,
  useTrackLineage: () => m,
  useDeleteLineage: () => m,
  useRecordQualityMetric: () => m,
  useCreateClassification: () => m,
}))

describe('DataGovernance page', () => {
  it('renders the tab shell and empty catalog state', () => {
    render(<DataGovernance />)
    expect(screen.getByText('Data Governance')).toBeInTheDocument()
    expect(screen.getByText('Asset Catalog')).toBeInTheDocument()
    expect(screen.getByText('Data Lineage')).toBeInTheDocument()
    expect(screen.getByText('Quality Metrics')).toBeInTheDocument()
    expect(screen.getByText('Sensitivity Labels')).toBeInTheDocument()
    expect(screen.getByText(/No assets registered yet/)).toBeInTheDocument()
  })
})
