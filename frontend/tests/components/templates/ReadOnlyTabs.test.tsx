import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { RoleRegisterTab } from '@/components/templates/RoleRegisterTab'
import { AccessReviewTab } from '@/components/templates/AccessReviewTab'
import { AuditTrailTab } from '@/components/templates/AuditTrailTab'
import { ComplianceDocsTab } from '@/components/templates/ComplianceDocsTab'

const registerFilters = vi.fn()

vi.mock('@/hooks/useTemplates', () => ({
  useRoleRegister: (filters: unknown) => {
    registerFilters(filters)
    return {
      data: {
        roles: [{
          role_name: 'ROLE_A', role_scope: 'ACCOUNT', parent_role: 'ROOT', child_roles: ['ROLE_B'],
          business_owner: 'owner@x', is_bespoke: false, is_enabled: true, review_frequency_days: 90,
        }],
        total: 1, scopes: ['ACCOUNT', 'DATABASE'],
      },
      isLoading: false, error: null,
    }
  },
  useDownload: () => ({ mutate: vi.fn(), isPending: false, isError: false, error: null }),
  useAccessReview: () => ({
    data: {
      checklist: [{ category: 'User Access', item: 'Verify roles', owner: 'Manager', target: '100%' }],
      progress_implemented: false, progress_note: 'Not yet implemented: review progress.',
    },
    isLoading: false, error: null,
  }),
  useAuditTrail: () => ({
    data: {
      entries: [{ trail_id: 't1', entity_type: 'TEMPLATE', entity_id: 'e1', action: 'CREATE', timestamp: '2026-01-01T00:00:00Z', user_id: 'u', details: 'Created x' }],
      total: 5, returned: 1,
    },
    isLoading: false, error: null,
  }),
  useAuditSummary: () => ({
    data: { period: 'month', since: '', total: 5, by_action: { CREATE: 5 }, by_entity_type: { TEMPLATE: 5 } },
    isLoading: false, error: null,
  }),
  useComplianceDocs: () => ({
    data: {
      frameworks: [{ id: 'SOC2', name: 'SOC 2 Type II', controls: [{ ref: 'CC6.1', title: 'Access', evidence: ['RBAC export'] }] }],
      documents: [], assessment_implemented: false, assessment_note: 'Not yet implemented: automated assessment.',
      unavailable: ['PDF not implemented.'],
    },
    isLoading: false, error: null,
  }),
}))

describe('read-oriented templates tabs', () => {
  it('RoleRegisterTab renders live rows, details and passes filters', () => {
    render(<RoleRegisterTab />)
    fireEvent.click(screen.getByText('ROLE_A'))
    expect(screen.getByText(/Child roles: ROLE_B/)).toBeInTheDocument()
    fireEvent.change(screen.getByLabelText('Search role name'), { target: { value: 'ROLE' } })
    expect(registerFilters).toHaveBeenLastCalledWith({ scope: undefined, search: 'ROLE' })
  })

  it('AccessReviewTab shows checklist and the not-implemented progress note', () => {
    render(<AccessReviewTab />)
    expect(screen.getByText('Verify roles')).toBeInTheDocument()
    expect(screen.getByRole('note')).toHaveTextContent('Not yet implemented: review progress.')
  })

  it('AuditTrailTab shows entries and counts', () => {
    render(<AuditTrailTab />)
    expect(screen.getByText('Created x')).toBeInTheDocument()
    expect(screen.getByText('Showing 1 of 5 entries')).toBeInTheDocument()
    expect(screen.getByText('Total entries: 5')).toBeInTheDocument()
  })

  it('ComplianceDocsTab shows requirements, no verdicts, and empty exports', () => {
    render(<ComplianceDocsTab />)
    expect(screen.getByText('CC6.1')).toBeInTheDocument()
    expect(screen.getAllByRole('note')[0]).toHaveTextContent('Not yet implemented')
    expect(screen.queryByText(/PASSED|COMPLIANT/)).toBeNull()
    expect(screen.getByText(/No documents exported yet/)).toBeInTheDocument()
  })
})
