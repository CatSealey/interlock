import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ModifyRoleForm } from '@/components/rbac/role-management/ModifyRoleForm'

const state = vi.hoisted(() => ({
  parent: { mutateAsync: vi.fn(), mutate: vi.fn(), reset: vi.fn(), isPending: false, isError: false, error: null as unknown, data: undefined as unknown },
  owner: { mutate: vi.fn(), reset: vi.fn(), isPending: false, isError: false, isSuccess: false, error: null as unknown },
}))
const role = (name: string, parent?: string, owner?: string) => ({ id: name, name, parent, businessOwner: owner })
vi.mock('@/hooks/useRBAC', () => ({
  useRoles: () => ({ data: [role('TOP__A'), role('MID__B', 'TOP__A', 'o@x.com'), role('SYSADMIN')] }),
  useUpdateRoleParent: () => state.parent,
  useUpdateRoleOwner: () => state.owner,
}))

const preview = (over = {}) => ({
  dry_run: true, provider_synced: false,
  preview: { role_name: 'MID__B', old_parent: 'TOP__A', new_parent: null, unchanged: false,
    provider_statements: ['REVOKE ROLE MID__B FROM ROLE TOP__A;'], provider_sync_available: true, ...over },
})

describe('ModifyRoleForm', () => {
  beforeEach(() => {
    state.parent = { mutateAsync: vi.fn().mockResolvedValue(undefined), mutate: vi.fn(), reset: vi.fn(), isPending: false, isError: false, error: null, data: undefined }
    state.owner = { mutate: vi.fn(), reset: vi.fn(), isPending: false, isSuccess: false, isError: false, error: null }
  })

  it('does not offer protected roles', () => {
    render(<ModifyRoleForm />)
    const options = Array.from(screen.getByLabelText('Role to modify').querySelectorAll('option')).map((o) => o.textContent)
    expect(options).toContain('MID__B')
    expect(options).not.toContain('SYSADMIN')
  })

  it('previews first, and apply is disabled until a preview ran for the selection', async () => {
    const { rerender } = render(<ModifyRoleForm />)
    fireEvent.change(screen.getByLabelText('Role to modify'), { target: { value: 'MID__B' } })
    expect(screen.getByLabelText('New parent role')).toHaveValue('TOP__A')
    expect(screen.getByText('Update Parent').closest('button')).toBeDisabled()

    fireEvent.change(screen.getByLabelText('New parent role'), { target: { value: '' } })
    fireEvent.click(screen.getByText('Preview Change'))
    await waitFor(() => expect(state.parent.mutateAsync).toHaveBeenCalledWith({
      roleName: 'MID__B', request: { new_parent: null, dry_run: true, sync_provider: false },
    }))
    state.parent.data = preview()
    rerender(<ModifyRoleForm />)
    expect(screen.getByTestId('parent-preview')).toHaveTextContent('TOP__A -> none')
    expect(screen.getByText('Update Parent').closest('button')).toBeEnabled()

    fireEvent.click(screen.getByText('Update Parent'))
    expect(state.parent.mutate).toHaveBeenCalledWith(
      { roleName: 'MID__B', request: { new_parent: null, sync_provider: false } }, expect.anything())
  })

  it('shows provider statements when syncing and blocks no-op apply', async () => {
    state.parent.data = preview()
    const { rerender } = render(<ModifyRoleForm />)
    fireEvent.change(screen.getByLabelText('Role to modify'), { target: { value: 'MID__B' } })
    fireEvent.click(screen.getByLabelText('Sync provider'))
    fireEvent.click(screen.getByText('Preview Change'))
    await waitFor(() => expect(state.parent.mutateAsync).toHaveBeenCalled())
    state.parent.data = preview({ unchanged: true })
    rerender(<ModifyRoleForm />)
    expect(screen.getByText(/No change/)).toBeInTheDocument()
    expect(screen.getByText('Update Parent').closest('button')).toBeDisabled()
  })

  it('surfaces API errors', () => {
    state.parent.isError = true
    state.parent.error = { response: { data: { error: { message: 'Circular dependency detected' } } } }
    render(<ModifyRoleForm />)
    fireEvent.change(screen.getByLabelText('Role to modify'), { target: { value: 'MID__B' } })
    expect(screen.getByRole('alert')).toHaveTextContent('Circular dependency detected')
  })

  it('updates the owner', () => {
    render(<ModifyRoleForm />)
    fireEvent.change(screen.getByLabelText('Role to modify'), { target: { value: 'MID__B' } })
    fireEvent.click(screen.getByLabelText('Update Business Owner'))
    fireEvent.change(screen.getByLabelText('Business owner'), { target: { value: ' new@x.com ' } })
    fireEvent.click(screen.getByText('Update Owner'))
    expect(state.owner.mutate).toHaveBeenCalledWith({ roleName: 'MID__B', businessOwner: 'new@x.com' })
  })
})
