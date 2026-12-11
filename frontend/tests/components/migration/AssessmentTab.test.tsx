import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { AssessmentTab } from '@/components/migration/AssessmentTab'

const state: { current: Record<string, unknown> } = { current: {} }
vi.mock('@/hooks/useProvider', () => ({ useProviderName: () => 'Snowflake' }))
vi.mock('@/hooks/useMigration', () => ({ useAssessment: () => state.current }))

const base = { refetch: vi.fn(), isFetching: false, isLoading: false, error: null }

describe('AssessmentTab', () => {
  beforeEach(() => { state.current = { ...base } })

  it('shows loading', () => {
    state.current = { ...base, isLoading: true }
    render(<AssessmentTab />)
    expect(screen.getByRole('status', { name: 'Loading' })).toBeInTheDocument()
  })

  it('shows API error message', () => {
    state.current = { ...base, error: { response: { data: { error: { message: 'boom' } } } } }
    render(<AssessmentTab />)
    expect(screen.getByText('boom')).toBeInTheDocument()
  })

  it('shows empty state with warning when no roles', () => {
    state.current = { ...base, data: { total_roles: 0, warnings: ['Provider returned no roles'], findings: [] } }
    render(<AssessmentTab />)
    expect(screen.getByText('Provider returned no roles')).toBeInTheDocument()
    expect(screen.getByText(/No roles were returned/)).toBeInTheDocument()
  })

  it('renders live metrics and findings', () => {
    state.current = {
      ...base,
      data: {
        total_roles: 12, system_roles: 3, conforming_roles: 2, non_conforming_roles: ['A', 'B'],
        hierarchy_edges: 5, cycles: [], orphan_roles: [], normalization_score: 50, warnings: [],
        findings: [{ severity: 'WARNING', code: 'X', message: '2 custom roles need mapping', items: ['A', 'B'] }],
      },
    }
    render(<AssessmentTab />)
    expect(screen.getByText('12')).toBeInTheDocument()
    expect(screen.getByText('50%')).toBeInTheDocument()
    expect(screen.getByText('2 custom roles need mapping')).toBeInTheDocument()
  })
})
