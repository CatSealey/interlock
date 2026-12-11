import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import PolicyReviewTab from '@/components/fgac/policy-review/PolicyReviewTab'

const preview = vi.hoisted(() => ({
  value: {
    mutate: vi.fn(), reset: vi.fn(), isPending: false, isError: false,
    error: null as unknown, data: undefined as unknown,
  },
}))
vi.mock('@/hooks/useSecurityGovernance', () => ({
  useSecurityGovernance: () => ({
    reviews: { data: [] },
    decideReview: { mutate: vi.fn(), isPending: false },
    diff: { mutate: vi.fn(), isPending: false, data: undefined },
    sqlPreview: preview.value,
  }),
}))

describe('PolicyReviewTab SQL generation', () => {
  beforeEach(() => {
    preview.value = { mutate: vi.fn(), reset: vi.fn(), isPending: false, isError: false, error: null, data: undefined }
  })

  it('generates for the selected type', () => {
    render(<PolicyReviewTab />)
    fireEvent.click(screen.getByText('Generate SQL Statements'))
    expect(preview.value.mutate).toHaveBeenCalledWith('RLS')
    fireEvent.click(screen.getByText('Masking Policies'))
    fireEvent.click(screen.getByText('Generate SQL Statements'))
    expect(preview.value.mutate).toHaveBeenLastCalledWith('MASKING')
    fireEvent.click(screen.getByText('Tag-Based Rules'))
    fireEvent.click(screen.getByText('Generate SQL Statements'))
    expect(preview.value.mutate).toHaveBeenLastCalledWith('TAG')
  })

  it('shows SQL and copies it', async () => {
    const writeText = vi.fn().mockResolvedValue(undefined)
    Object.assign(navigator, { clipboard: { writeText } })
    preview.value.data = {
      policy_type: 'RLS', available: true, reason: null, sql: 'CREATE ROW ACCESS POLICY x;',
      items: [{ policy_name: 'bad', target: 'T', statements: [], error: 'no columns' }],
    }
    render(<PolicyReviewTab />)
    expect(screen.getByText('CREATE ROW ACCESS POLICY x;')).toBeInTheDocument()
    expect(screen.getByText(/Skipped bad \(T\): no columns/)).toBeInTheDocument()
    fireEvent.click(screen.getByText('Copy to clipboard'))
    await waitFor(() => expect(writeText).toHaveBeenCalledWith('CREATE ROW ACCESS POLICY x;'))
  })

  it('shows an explicit not-available state', () => {
    preview.value.data = { policy_type: 'TAG', available: false, reason: 'no gateway', sql: '', items: [] }
    render(<PolicyReviewTab />)
    expect(screen.getByText(/Not available: no gateway/)).toBeInTheDocument()
    expect(screen.getByText('Copy to clipboard').closest('button')).toBeDisabled()
  })

  it('shows loading and error states', () => {
    preview.value.isPending = true
    const { unmount } = render(<PolicyReviewTab />)
    expect(screen.getByRole('status')).toHaveTextContent('Generating')
    unmount()
    preview.value.isPending = false
    preview.value.isError = true
    preview.value.error = { response: { data: { detail: 'boom' } } }
    render(<PolicyReviewTab />)
    expect(screen.getByRole('alert')).toHaveTextContent('boom')
  })
})
