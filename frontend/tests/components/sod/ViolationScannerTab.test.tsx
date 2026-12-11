import { fireEvent, render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ViolationScannerTab } from '@/components/sod/ViolationScannerTab'
import type { SoDViolation } from '@/types/sod'

const scanState = vi.hoisted(() => ({
  value: { mutate: vi.fn(), isPending: false, isError: false, error: null as unknown, data: undefined as unknown },
}))
vi.mock('@/hooks/useSoD', () => ({
  useScanSoDViolations: () => scanState.value,
  useResolveSoDViolation: () => ({ mutate: vi.fn(), isPending: false }),
}))

const v = (id: string, severity: string, resolved = false): SoDViolation => ({
  violation_id: id, constraint_name: 'C', user_or_role: `user_${id}`, violation_type: 'USER',
  role_a: 'A', role_b: 'B', severity, is_resolved: resolved,
})
const violations = [v('1', 'CRITICAL'), v('2', 'LOW'), v('3', 'HIGH', true)]

describe('ViolationScannerTab', () => {
  beforeEach(() => {
    scanState.value = { mutate: vi.fn(), isPending: false, isError: false, error: null, data: undefined }
  })

  it('severity filter actually filters', () => {
    render(<ViolationScannerTab violations={violations} />)
    expect(screen.getByText('user_1')).toBeInTheDocument()
    expect(screen.getByText('user_2')).toBeInTheDocument()
    fireEvent.change(screen.getByLabelText('Severity filter'), { target: { value: 'CRITICAL' } })
    expect(screen.getByText('user_1')).toBeInTheDocument()
    expect(screen.queryByText('user_2')).not.toBeInTheDocument()
    expect(screen.queryByText('user_3')).not.toBeInTheDocument()
  })

  it('scan button triggers the scan mutation', () => {
    render(<ViolationScannerTab violations={[]} />)
    fireEvent.click(screen.getByText('Scan for Violations'))
    expect(scanState.value.mutate).toHaveBeenCalled()
  })

  it('shows scan results with warnings', () => {
    scanState.value.data = {
      constraints_scanned: 3, users_evaluated: 9, new_violation_count: 1, already_open_count: 2,
      hierarchy_available: false, warnings: ['only directly granted roles evaluated'], new_violations: [],
    }
    render(<ViolationScannerTab violations={[]} />)
    expect(screen.getByText(/1 new violation, 2 already open/)).toBeInTheDocument()
    expect(screen.getByText(/only directly granted roles/)).toBeInTheDocument()
  })

  it('shows an explicit error, not an all-clear', () => {
    scanState.value.isError = true
    scanState.value.error = { response: { data: { detail: 'Cannot read role and grant data' } } }
    render(<ViolationScannerTab violations={[]} />)
    expect(screen.getByRole('alert')).toHaveTextContent('Cannot read role and grant data')
  })

  it('shows loading state', () => {
    scanState.value.isPending = true
    render(<ViolationScannerTab violations={[]} />)
    expect(screen.getByRole('status')).toHaveTextContent(/Scanning/)
  })
})
