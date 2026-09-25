import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { DataIngestionPanel } from '@/components/monitoring/data-ingestion/DataIngestionPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  usePipes: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
  useRefreshPipe: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  usePausePipe: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useResumePipe: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
}))

describe('DataIngestionPanel error state', () => {
  it('renders an error message when the ingestion fleet fails to load', () => {
    render(<DataIngestionPanel />)
    expect(screen.getByText(/Failed to fetch the ingestion fleet/i)).toBeInTheDocument()
  })
})
