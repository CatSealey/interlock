import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import Migration from '@/pages/Migration'

vi.mock('@/hooks/useSettings', () => ({ useSettings: () => ({ data: undefined }) }))
vi.mock('@/hooks/useProvider', () => ({ useProviderName: () => 'Snowflake' }))
vi.mock('@/hooks/useMigration', () => ({
  useAssessment: () => ({ data: undefined, isLoading: false, error: null, refetch: vi.fn(), isFetching: false }),
}))

describe('Migration page', () => {
  it('renders the tab shell', () => {
    render(<Migration />)
    expect(screen.getByText('Migration Studio')).toBeInTheDocument()
    for (const t of ['Assessment', 'Import & Normalize', 'Plan & Dry Run', 'Staged Execution', 'Cleanup', 'Sector-Specific', 'Post-Migration']) {
      expect(screen.getAllByText(t).length).toBeGreaterThan(0)
    }
  })
})
