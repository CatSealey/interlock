import { fireEvent, render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ExpiredGrantsTab } from '@/components/rbac/guardrails/ExpiredGrantsTab'

const trigger = vi.hoisted(() => ({
  value: { mutate: vi.fn(), isPending: false, isError: false, data: undefined as unknown, variables: undefined as unknown },
}))
vi.mock('@/hooks/useAutoRevoke', () => ({ useTriggerAutoRevoke: () => trigger.value }))
vi.mock('@/hooks/useProvider', () => ({ useProviderName: () => 'Snowflake' }))

const grants = [{ role_name: 'R', user_name: 'u', expiration_date: '2020-01-01', days_until_expiration: -5 }]
const dry = (total: number) => ({
  success: true, revoked_count: 0, failed_count: 0, total_expired: total, dry_run: true,
  message: `Dry run: ${total} expired binding(s) would be revoked; nothing was changed`,
  planned_revocations: total ? [{ role_name: 'R', grantee_name: 'u', grantee_type: 'USER', binding_id: 'b1' }] : [],
})

describe('ExpiredGrantsTab', () => {
  beforeEach(() => {
    trigger.value = { mutate: vi.fn(), isPending: false, isError: false, data: undefined, variables: undefined }
    vi.stubGlobal('confirm', vi.fn(() => true))
  })

  it('real revoke is disabled until a dry run finds something', () => {
    render(<ExpiredGrantsTab grants={grants} />)
    expect(screen.getByText('Revoke Expired Now').closest('button')).toBeDisabled()
    fireEvent.click(screen.getByText('Preview (dry run)'))
    expect(trigger.value.mutate).toHaveBeenCalledWith({ dry_run: true })
  })

  it('shows what would be revoked then enables the real revoke', () => {
    trigger.value.data = dry(1)
    render(<ExpiredGrantsTab grants={grants} />)
    expect(screen.getByText('Revoke R from u (USER)')).toBeInTheDocument()
    const real = screen.getByText('Revoke Expired Now').closest('button')!
    expect(real).toBeEnabled()
    fireEvent.click(real)
    expect(trigger.value.mutate).toHaveBeenCalledWith({ dry_run: false })
  })

  it('keeps real revoke disabled when the preview finds nothing', () => {
    trigger.value.data = dry(0)
    render(<ExpiredGrantsTab grants={grants} />)
    expect(screen.getByText('Revoke Expired Now').closest('button')).toBeDisabled()
    expect(screen.getByText(/Nothing to revoke/)).toBeInTheDocument()
  })

  it('does not revoke when confirm is declined', () => {
    trigger.value.data = dry(1)
    vi.stubGlobal('confirm', vi.fn(() => false))
    render(<ExpiredGrantsTab grants={grants} />)
    fireEvent.click(screen.getByText('Revoke Expired Now'))
    expect(trigger.value.mutate).not.toHaveBeenCalled()
  })

  it('shows the real run outcome', () => {
    trigger.value.data = { ...dry(1), dry_run: false, revoked_count: 1, message: 'Revoked 1 expired bindings, 0 failed' }
    render(<ExpiredGrantsTab grants={grants} />)
    expect(screen.getByRole('status')).toHaveTextContent('Revoked 1')
    expect(screen.getByText('Revoke Expired Now').closest('button')).toBeDisabled()
  })
})
