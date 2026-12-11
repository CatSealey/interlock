import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { ScanResults } from '@/components/health-checks/ScanResults'
import type { ScanRunDTO } from '@/types/health-checks'

const base: ScanRunDTO = {
  scan_id: 's', scan_type: 'T', implemented: true, message: '', violations: [], violation_count: 0,
}

describe('ScanResults', () => {
  it('shows idle hint', () => {
    render(<ScanResults isPending={false} error={null} idleHint="hint" />)
    expect(screen.getByText('hint')).toBeInTheDocument()
  })

  it('shows pending', () => {
    render(<ScanResults isPending error={null} idleHint="" />)
    expect(screen.getByText('Scanning...')).toBeInTheDocument()
  })

  it('shows error', () => {
    render(<ScanResults isPending={false} error={new Error('nope')} idleHint="" />)
    expect(screen.getByRole('alert')).toHaveTextContent('nope')
  })

  it('does not claim healthy when scanner is not implemented', () => {
    render(
      <ScanResults
        isPending={false}
        error={null}
        idleHint=""
        result={{ ...base, implemented: false, message: 'does not query Snowflake' }}
      />,
    )
    expect(screen.getByRole('status')).toHaveTextContent(/not yet implemented/i)
    expect(screen.queryByText(/No issues found/)).not.toBeInTheDocument()
  })

  it('shows no issues when implemented and empty', () => {
    render(<ScanResults isPending={false} error={null} idleHint="" result={base} />)
    expect(screen.getByText(/No issues found/)).toBeInTheDocument()
  })

  it('lists violations', () => {
    render(
      <ScanResults
        isPending={false}
        error={null}
        idleHint=""
        result={{ ...base, violation_count: 1, violations: [{ affected_entity: 'BOB', severity: 'HIGH' }] }}
      />,
    )
    expect(screen.getByText('BOB')).toBeInTheDocument()
    expect(screen.getByText('HIGH')).toBeInTheDocument()
  })
})
