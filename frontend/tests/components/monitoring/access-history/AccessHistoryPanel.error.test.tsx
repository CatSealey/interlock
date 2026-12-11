import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { AccessHistoryPanel } from '@/components/monitoring/access-history/AccessHistoryPanel'

vi.mock('@/hooks/useMonitoring', () => ({
  useAccessEvents: () => ({ data: undefined, isLoading: false, error: new Error('network error') }),
  useExfiltrationFlags: () => ({ data: [] }),
  useLineage: () => ({ data: undefined, isLoading: false }),
}))

describe('AccessHistoryPanel error state', () => {
  it('renders an error message when access history fails to load', () => {
    render(<AccessHistoryPanel />)
    expect(screen.getByText(/Failed to fetch access history/i)).toBeInTheDocument()
  })
})
