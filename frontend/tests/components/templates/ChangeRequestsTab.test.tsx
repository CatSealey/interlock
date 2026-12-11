import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { ChangeRequestsTab } from '@/components/templates/ChangeRequestsTab'

const submit = vi.fn()

vi.mock('@/hooks/useTemplates', () => ({
  useChangeRequests: () => ({
    data: {
      items: [{
        request_id: 'CR-1', kind: 'CHANGE_REQUEST', submitted_at: '2026-01-01T00:00:00Z', status: 'PENDING',
        payload: { change_type: 'GRANT', affected_user: 'bob' }, note: '',
      }],
      total: 1, workflow_note: 'Requests are recorded in the audit trail only.',
    },
    isLoading: false, error: null,
  }),
  useRoleRegister: () => ({
    data: { roles: [{ role_name: 'ROLE_A', role_scope: 'ACCOUNT', child_roles: [], is_bespoke: false, is_enabled: true, review_frequency_days: 90 }], total: 1, scopes: [] },
    error: null,
  }),
  useSubmitChangeRequest: () => ({ mutate: submit, isPending: false, isError: false, error: null }),
}))

describe('ChangeRequestsTab', () => {
  it('states honestly that requests are only recorded and lists real records', () => {
    render(<ChangeRequestsTab />)
    expect(screen.getAllByRole('note')[0]).toHaveTextContent('recorded in the audit trail only')
    expect(screen.getByText(/CR-1/)).toBeInTheDocument()
    expect(screen.getByText('PENDING')).toBeInTheDocument()
  })

  it('submits the form payload', () => {
    render(<ChangeRequestsTab />)
    fireEvent.change(screen.getByLabelText('Your name'), { target: { value: 'Ann' } })
    fireEvent.change(screen.getByLabelText('Your email'), { target: { value: 'a@x.com' } })
    fireEvent.change(screen.getByLabelText('Manager name'), { target: { value: 'Mo' } })
    fireEvent.change(screen.getByLabelText('User affected'), { target: { value: 'bob' } })
    fireEvent.change(screen.getByLabelText('Business justification (required)'), { target: { value: 'because' } })
    fireEvent.submit(screen.getByRole('form', { name: 'Change request form' }))
    expect(submit.mock.calls[0][0]).toMatchObject({
      requester_name: 'Ann', affected_user: 'bob', business_justification: 'because', change_type: 'GRANT',
    })
  })
})
