import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { AssetCatalogTab } from '@/components/data-governance/AssetCatalogTab'

const register = vi.fn()
const del = vi.fn()
const assetsState = vi.hoisted(() => ({ value: {} as Record<string, unknown> }))

vi.mock('@/hooks/useDataGovernance', () => ({
  useDataAssets: () => assetsState.value,
  useGovernanceSummary: () => ({
    data: { total_assets: 2, sensitive_assets: 1, assets_with_steward: 1, steward_coverage_pct: 50, lineage_flows: 3 },
    isLoading: false, error: null,
  }),
  useRegisterAsset: () => ({ mutate: register, isPending: false, error: null }),
  useDeleteAsset: () => ({ mutate: del, isPending: false, error: null }),
}))

const asset = (id: string, name: string) => ({
  asset_id: id, asset_name: name, asset_type: 'TABLE', classification: 'PUBLIC',
  owner: 'o@x.com', tags: [], steward_email: null, last_modified_at: null,
})

describe('AssetCatalogTab', () => {
  it('lists assets from the API, filters, and deletes', () => {
    assetsState.value = { data: [asset('1', 'CUSTOMERS'), asset('2', 'ORDERS')], isLoading: false, error: null }
    render(<AssetCatalogTab />)
    expect(screen.getByText('CUSTOMERS')).toBeInTheDocument()
    expect(screen.getByText('50%')).toBeInTheDocument()
    fireEvent.change(screen.getByLabelText('Search catalog'), { target: { value: 'ord' } })
    expect(screen.queryByText('CUSTOMERS')).not.toBeInTheDocument()
    fireEvent.click(screen.getByLabelText('Delete ORDERS'))
    expect(del).toHaveBeenCalledWith('2')
  })

  it('shows loading, error and empty states', () => {
    assetsState.value = { data: undefined, isLoading: true, error: null }
    const { rerender } = render(<AssetCatalogTab />)
    expect(screen.getByText('Loading assets...')).toBeInTheDocument()
    assetsState.value = { data: undefined, isLoading: false, error: new Error('boom') }
    rerender(<AssetCatalogTab />)
    expect(screen.getByRole('alert')).toHaveTextContent('Failed to load assets: boom')
    assetsState.value = { data: [], isLoading: false, error: null }
    rerender(<AssetCatalogTab />)
    expect(screen.getByText(/No assets registered yet/)).toBeInTheDocument()
  })

  it('submits the register form', () => {
    assetsState.value = { data: [], isLoading: false, error: null }
    render(<AssetCatalogTab />)
    fireEvent.change(screen.getByLabelText('Asset ID'), { target: { value: 'A1' } })
    fireEvent.change(screen.getByLabelText('Asset name'), { target: { value: 'A' } })
    fireEvent.change(screen.getByLabelText('Owner email'), { target: { value: 'o@x.com' } })
    fireEvent.click(screen.getByText('Register Asset', { selector: 'button' }))
    expect(register).toHaveBeenCalledWith(
      expect.objectContaining({ asset_id: 'A1', asset_name: 'A', owner: 'o@x.com', classification: 'PUBLIC' }),
      expect.anything(),
    )
  })
})
