import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { Guide } from '@/components/guides/Guide'

const useGuide = vi.fn()
vi.mock('@/hooks/useKnowledgeBase', () => ({ useGuide: (...a: unknown[]) => useGuide(...a) }))

describe('Guide', () => {
  it('renders title and content', () => {
    useGuide.mockReturnValue({ data: { id: 'g', title: 'My Guide', content: 'Hello **world**' }, isLoading: false, isError: false })
    render(<Guide guideId="g" />)
    expect(screen.getByText('My Guide')).toBeInTheDocument()
    expect(screen.getByText('world')).toBeInTheDocument()
  })

  it('shows a fallback when the guide is missing', () => {
    useGuide.mockReturnValue({ data: undefined, isLoading: false, isError: true })
    render(<Guide guideId="g" />)
    expect(screen.getByText('Guide not found')).toBeInTheDocument()
  })

  it('renders nothing when hidden', () => {
    useGuide.mockReturnValue({ data: undefined, isLoading: false, isError: false })
    const { container } = render(<Guide guideId="g" show={false} />)
    expect(container).toBeEmptyDOMElement()
  })
})
