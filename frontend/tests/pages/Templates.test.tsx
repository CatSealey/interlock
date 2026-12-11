import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import Templates from '@/pages/Templates'

vi.mock('@/hooks/useSettings', () => ({ useSettings: () => ({ data: undefined }) }))
vi.mock('@/hooks/useTemplates', () => {
  const query = (data: unknown) => () => ({ data, isLoading: false, error: null })
  const mutation = () => ({ mutate: vi.fn(), isPending: false, isError: false, error: null })
  return {
    useTemplateLibrary: query({
      guides: [], templates: [], unavailable: [], supported_export_formats: [], unsupported_export_formats: [],
    }),
    useGuide: query(undefined),
    useCreateTemplate: mutation,
    useDeleteTemplate: mutation,
    useDownload: mutation,
    useSectors: query([]),
    useAccessReview: query({ checklist: [], progress_implemented: false, progress_note: 'n/a' }),
    useRoleRegister: query({ roles: [], total: 0, scopes: [] }),
    useChangeRequests: query({ items: [], total: 0, workflow_note: 'recorded only' }),
    useSubmitChangeRequest: mutation,
    useBespokeRequests: query({ items: [], total: 0, workflow_note: 'recorded only' }),
    useSubmitBespokeRequest: mutation,
    useComplianceDocs: query({
      frameworks: [], documents: [], assessment_implemented: false, assessment_note: 'x', unavailable: [],
    }),
    useBestPractices: query([]),
    useTraining: query({ onboarding: [], scenarios: [], unavailable: [] }),
    useAuditTrail: query({ entries: [], total: 0, returned: 0 }),
    useAuditSummary: query({ period: 'month', since: '', total: 0, by_action: {}, by_entity_type: {} }),
  }
})

describe('Templates page', () => {
  it('renders the tab shell and switches tabs without crashing', () => {
    render(<Templates />)
    expect(screen.getByText('Governance Templates')).toBeInTheDocument()
    expect(screen.getByText('Template Library')).toBeInTheDocument()
    expect(screen.getByText('Audit Trail')).toBeInTheDocument()
    fireEvent.click(screen.getByText('Audit Trail'))
    expect(screen.getByText(/No audit entries match/)).toBeInTheDocument()
    fireEvent.click(screen.getByText('Role Register'))
    expect(screen.getByText(/No roles match/)).toBeInTheDocument()
  })
})
