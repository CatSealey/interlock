import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { StagedExecutionTab } from '@/components/migration/StagedExecutionTab'

const mutate = vi.fn()
vi.mock('@/hooks/useMigration', () => ({
  useExecutePhase: () => ({ mutate, isPending: false, error: null }),
}))
const maps = [{ target_role: 'FR_A', legacy_role: 'OLD_A' }]

describe('StagedExecutionTab', () => {
  it('shows empty notice without mappings', () => {
    render(<StagedExecutionTab mappings={[]} results={{}} onResult={vi.fn()} />)
    expect(screen.getByText(/No role mappings loaded/)).toBeInTheDocument()
  })

  it('previews by default and gates real execution on confirmation', () => {
    render(<StagedExecutionTab mappings={maps} results={{}} onResult={vi.fn()} />)
    const exec = screen.getByRole('button', { name: /Execute phase 1/i })
    expect(exec).toBeDisabled()
    fireEvent.click(screen.getByRole('button', { name: /Preview phase 1/i }))
    expect(mutate).toHaveBeenCalledWith(expect.objectContaining({ phase: 1, dry_run: true, confirm: false }), expect.anything())
    fireEvent.click(screen.getByRole('checkbox'))
    expect(exec).not.toBeDisabled()
    fireEvent.click(exec)
    expect(mutate).toHaveBeenLastCalledWith(expect.objectContaining({ phase: 1, dry_run: false, confirm: true }), expect.anything())
  })

  it('shows failed phase status', () => {
    const r = { phase: 1, title: 't', dry_run: false, executed: true, succeeded: 0, failed: 1, skipped: 0, message: 'halted',
      statements: [{ phase: 1, action: 'CREATE_ROLE', sql: 'CREATE ROLE X', status: 'FAILED', detail: 'denied' }] }
    render(<StagedExecutionTab mappings={maps} results={{ 1: r }} onResult={vi.fn()} />)
    expect(screen.getByText('Failed')).toBeInTheDocument()
    expect(screen.getByText(/denied/)).toBeInTheDocument()
  })
})
