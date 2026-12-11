import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ExceptionAuditTab } from '@/components/sod/ExceptionAuditTab'
import { ExceptionRequestPanel } from '@/components/sod/ExceptionRequestPanel'
import { classifyException } from '@/components/sod/exceptionStatus'
import type { SoDException } from '@/types/user-governance'

const state = vi.hoisted(() => ({
  exceptions: [] as unknown[],
  mutateAsync: vi.fn(),
  error: null as unknown,
}))
vi.mock('@/hooks/useRoleAssignment', () => ({
  useSoDExceptions: () => ({ data: state.exceptions, isLoading: false, error: state.error }),
  useRequestSoDException: () => ({ mutateAsync: state.mutateAsync, isPending: false }),
}))
vi.mock('@/hooks/useUser', () => ({ useUsers: () => ({ data: [{ userName: 'ANN' }] }) }))

const ex = (id: string, status: string, expiration_date: string | null = null): SoDException => ({
  exception_id: id, user_name: `u_${id}`, role_name: 'R', conflict_rule_id: 'C1', severity: 'HIGH',
  justification: `why ${id}`, status, expiration_date,
})
const PAST = '2000-01-01T00:00:00Z'
const FUTURE = '2999-01-01T00:00:00Z'

describe('classifyException', () => {
  it('maps real status + expiry to sub-views', () => {
    expect(classifyException(ex('a', 'PENDING_APPROVAL'))).toBe('PENDING')
    expect(classifyException(ex('b', 'PARTIALLY_APPROVED'))).toBe('PENDING')
    expect(classifyException(ex('c', 'APPROVED', FUTURE))).toBe('APPROVED')
    expect(classifyException(ex('d', 'EXECUTED'))).toBe('APPROVED')
    expect(classifyException(ex('e', 'APPROVED', PAST))).toBe('EXPIRED')
    expect(classifyException(ex('f', 'REJECTED', PAST))).toBe('DENIED')
  })
})

describe('ExceptionAuditTab', () => {
  beforeEach(() => {
    state.error = null
    state.exceptions = [
      ex('p', 'PENDING_APPROVAL'), ex('a', 'APPROVED', FUTURE), ex('x', 'APPROVED', PAST), ex('d', 'REJECTED'),
    ]
  })

  it('switches sub-views using real status', () => {
    render(<ExceptionAuditTab />)
    expect(screen.getByText('u_p')).toBeInTheDocument()
    expect(screen.queryByText('u_a')).not.toBeInTheDocument()
    fireEvent.click(screen.getByRole('tab', { name: /Approved/ }))
    expect(screen.getByText('u_a')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('tab', { name: /Expired/ }))
    expect(screen.getByText('u_x')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('tab', { name: /Denied/ }))
    expect(screen.getByText('u_d')).toBeInTheDocument()
  })

  it('shows an error state', () => {
    state.error = new Error('boom')
    render(<ExceptionAuditTab />)
    expect(screen.getByRole('alert')).toHaveTextContent('boom')
  })
})

describe('ExceptionRequestPanel', () => {
  const constraints = [{
    constraint_name: 'C1', constraint_type: 'MUTUAL_EXCLUSION', role_or_function_a: 'PAY_CREATE',
    role_or_function_b: 'PAY_APPROVE', severity: 'HIGH', is_enabled: true,
  }]

  beforeEach(() => {
    state.error = null
    state.exceptions = [ex('a', 'APPROVED', FUTURE), ex('x', 'APPROVED', PAST), ex('d', 'REJECTED')]
    state.mutateAsync.mockReset()
  })

  it('lists only active exceptions', () => {
    render(<ExceptionRequestPanel constraints={constraints} />)
    expect(screen.getByText('u_a')).toBeInTheDocument()
    expect(screen.queryByText('u_x')).not.toBeInTheDocument()
    expect(screen.queryByText('u_d')).not.toBeInTheDocument()
  })

  it('submits the real payload', async () => {
    state.mutateAsync.mockResolvedValue({ status: 'PENDING_APPROVAL', user_name: 'ANN', conflict_rule_id: 'C1' })
    render(<ExceptionRequestPanel constraints={constraints} />)
    const submit = screen.getByText('Submit Exception Request')
    expect(submit).toBeDisabled()
    fireEvent.change(screen.getByLabelText('User'), { target: { value: 'ANN' } })
    fireEvent.change(screen.getByLabelText('Conflict rule'), { target: { value: 'C1' } })
    fireEvent.change(screen.getByLabelText('Role requested'), { target: { value: 'PAY_APPROVE' } })
    fireEvent.change(screen.getByLabelText('Duration'), { target: { value: '60' } })
    fireEvent.change(screen.getByLabelText('Justification'), { target: { value: ' ticket 1 ' } })
    fireEvent.click(submit)
    await waitFor(() =>
      expect(state.mutateAsync).toHaveBeenCalledWith({
        user_name: 'ANN', role_name: 'PAY_APPROVE', justification: 'ticket 1', expiration_days: 60,
      }),
    )
  })

  it('surfaces API refusal', async () => {
    state.mutateAsync.mockRejectedValue({ response: { data: { detail: 'No SoD conflict found' } } })
    render(<ExceptionRequestPanel constraints={constraints} />)
    fireEvent.change(screen.getByLabelText('User'), { target: { value: 'ANN' } })
    fireEvent.change(screen.getByLabelText('Conflict rule'), { target: { value: 'C1' } })
    fireEvent.change(screen.getByLabelText('Role requested'), { target: { value: 'PAY_CREATE' } })
    fireEvent.change(screen.getByLabelText('Justification'), { target: { value: 'x' } })
    fireEvent.click(screen.getByText('Submit Exception Request'))
    expect(await screen.findByRole('alert')).toHaveTextContent('No SoD conflict found')
  })
})
