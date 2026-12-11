import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import KnowledgeBase from '@/pages/KnowledgeBase'

const doc = { id: 'guides/a.md', name: 'A Guide', category: 'guides', filename: 'a.md', file_type: '.md', content_type: 'markdown', size: 2048, modified: '2026-01-01 10:00' }

vi.mock('@/hooks/useSettings', () => ({ useSettings: () => ({ data: undefined }) }))
vi.mock('@/hooks/useKnowledgeBase', () => ({
  useDocuments: () => ({ data: [doc], isLoading: false, error: null }),
  useDocument: (id: string | null) => ({ data: id ? { ...doc, content: '# Hi\n\nBody text' } : undefined, isLoading: false, error: null }),
  useKnowledgeBaseSearch: (q: string) => ({ data: q ? { query: q, total: 1, results: [{ ...doc, occurrences: 3, preview: 'prev' }] } : undefined, isLoading: false, error: null }),
  useKnowledgeBaseInfo: () => ({ data: { total_documents: 1, total_size: 2048, most_recent: '2026-01-01 10:00', categories: [{ name: 'guides', document_count: 1, total_size: 2048 }], documents: [doc] }, isLoading: false, error: null }),
}))

describe('KnowledgeBase page', () => {
  it('lists documents and opens one', () => {
    render(<KnowledgeBase />)
    fireEvent.click(screen.getByText('A Guide'))
    expect(screen.getByText('Body text')).toBeInTheDocument()
  })

  it('shows info stats', () => {
    render(<KnowledgeBase />)
    fireEvent.click(screen.getByText('Information'))
    expect(screen.getByText('Total Documents')).toBeInTheDocument()
    expect(screen.getByText('2.0 KB', { selector: 'p' })).toBeInTheDocument()
  })

  it('searches after debounce', async () => {
    render(<KnowledgeBase />)
    fireEvent.click(screen.getByText('Search'))
    fireEvent.change(screen.getByLabelText('Search documentation'), { target: { value: 'rbac' } })
    expect(await screen.findByText(/Found 1 document/)).toBeInTheDocument()
  })
})
