import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { AccessHistoryPanel } from '@/components/monitoring/access-history/AccessHistoryPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  useAccessEvents: () => ({
    data: {
      items: [
        {
          query_id: 'QID_1',
          user_name: 'JDOE',
          executing_role: 'ANALYST',
          view_accessed: 'PII_VIEW',
          base_table_accessed: 'RAW.PII',
          base_columns_read: ['SSN'],
          rows_produced: 150000,
          exfiltration_flag: true,
        },
      ],
      hasMore: false,
    },
    isLoading: false,
    isFetching: false,
    error: null,
  }),
  useExfiltrationFlags: () => ({ data: [{ query_id: 'QID_1' }] }),
  useLineage: () => ({ data: undefined, isLoading: false }),
}))

describe('AccessHistoryPanel', () => {
  it('renders live access events with exfiltration flags', () => {
    render(<AccessHistoryPanel />)
    expect(screen.getByText('JDOE')).toBeInTheDocument()
    expect(screen.getByText('Flagged')).toBeInTheDocument()
  })

  it('opens the lineage view for a query', () => {
    render(<AccessHistoryPanel />)
    fireEvent.click(screen.getByRole('button', { name: /View/i }))
    expect(screen.getByText(/Lineage: QID_1/i)).toBeInTheDocument()
  })
})
