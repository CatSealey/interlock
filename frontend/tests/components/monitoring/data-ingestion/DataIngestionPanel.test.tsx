import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { DataIngestionPanel } from '@/components/monitoring/data-ingestion/DataIngestionPanel'

const refreshMutate = vi.fn()

vi.mock('@/hooks/useMonitoring', () => ({
  usePipes: () => ({
    data: {
      items: [
        {
          pipe_name: 'RAW_EVENTS_PIPE',
          status: 'RUNNING',
          failed_file: null,
          error_message: null,
          error_count_24h: 0,
        },
      ],
      hasMore: false,
    },
    isLoading: false,
    isFetching: false,
    error: null,
  }),
  useRefreshPipe: () => ({ mutate: refreshMutate, isPending: false, variables: undefined }),
  usePausePipe: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
  useResumePipe: () => ({ mutate: vi.fn(), isPending: false, variables: undefined }),
}))

describe('DataIngestionPanel', () => {
  it('renders live pipe status', () => {
    render(<DataIngestionPanel />)
    expect(screen.getByText('RAW_EVENTS_PIPE')).toBeInTheDocument()
    expect(screen.getByText('RUNNING')).toBeInTheDocument()
  })

  it('triggers a pipe refresh', () => {
    render(<DataIngestionPanel />)
    fireEvent.click(screen.getByRole('button', { name: /Refresh/i }))
    expect(refreshMutate).toHaveBeenCalledWith('RAW_EVENTS_PIPE')
  })
})
