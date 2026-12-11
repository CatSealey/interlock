import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { TemplateLibraryTab } from '@/components/templates/TemplateLibraryTab'

const download = vi.fn()
const create = vi.fn()
let libraryState: { data?: unknown; isLoading: boolean; error: unknown } = { isLoading: false, error: null }

vi.mock('@/hooks/useTemplates', () => ({
  useTemplateLibrary: () => libraryState,
  useGuide: () => ({ data: undefined, isLoading: false, error: null }),
  useCreateTemplate: () => ({ mutate: create, isPending: false, isError: false, error: null }),
  useDeleteTemplate: () => ({ mutate: vi.fn(), isPending: false, isError: false, error: null, variables: undefined }),
  useDownload: () => ({ mutate: download, isPending: false, isError: false, error: null }),
}))

const guide = {
  id: 'rbac-design', title: 'RBAC Design Guide', description: 'desc', type: 'RBAC Patterns',
  sector: 'All', template_type: 'RBAC_DESIGN', toc: ['Intro'],
}

describe('TemplateLibraryTab', () => {
  it('shows the loading state', () => {
    libraryState = { isLoading: true, error: null }
    render(<TemplateLibraryTab />)
    expect(screen.getByRole('status', { name: 'Loading' })).toBeInTheDocument()
  })

  it('shows the API error message', () => {
    libraryState = { isLoading: false, error: { response: { data: { error: { message: 'boom' } } } } }
    render(<TemplateLibraryTab />)
    expect(screen.getByText('boom')).toBeInTheDocument()
  })

  it('renders guides, unavailable items and an empty saved-templates state', () => {
    libraryState = {
      isLoading: false, error: null,
      data: {
        guides: [guide], templates: [],
        unavailable: [{ id: 'x', title: 'Security Statement', reason: 'Not yet implemented' }],
        supported_export_formats: [], unsupported_export_formats: [],
      },
    }
    render(<TemplateLibraryTab />)
    expect(screen.getAllByText('RBAC Design Guide').length).toBeGreaterThan(0)
    expect(screen.getByText(/Security Statement/)).toBeInTheDocument()
    expect(screen.getByText(/No templates saved yet/)).toBeInTheDocument()
  })

  it('downloads a guide in the chosen format', () => {
    libraryState = {
      isLoading: false, error: null,
      data: { guides: [guide], templates: [], unavailable: [], supported_export_formats: [], unsupported_export_formats: [] },
    }
    render(<TemplateLibraryTab />)
    fireEvent.change(screen.getAllByLabelText('Export format')[0], { target: { value: 'html' } })
    fireEvent.click(screen.getAllByText('Download')[0])
    expect(download).toHaveBeenCalledWith({ kind: 'guide', id: 'rbac-design', format: 'html' })
  })

  it('creates a template from a guide', () => {
    libraryState = {
      isLoading: false, error: null,
      data: { guides: [guide], templates: [], unavailable: [], supported_export_formats: [], unsupported_export_formats: [] },
    }
    render(<TemplateLibraryTab />)
    fireEvent.change(screen.getByLabelText('Template name'), { target: { value: 'Mine' } })
    fireEvent.change(screen.getByLabelText('Start from guide'), { target: { value: 'rbac-design' } })
    fireEvent.click(screen.getByText('Save template'))
    expect(create.mock.calls[0][0]).toMatchObject({
      template_name: 'Mine', template_type: 'RBAC_DESIGN', from_guide_id: 'rbac-design',
    })
  })
})
