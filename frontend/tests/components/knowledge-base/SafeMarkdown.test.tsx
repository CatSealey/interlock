import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { SafeMarkdown } from '@/components/knowledge-base/SafeMarkdown'
import { DocumentViewer } from '@/components/knowledge-base/DocumentViewer'

describe('SafeMarkdown', () => {
  it('renders headings, lists, tables and inline formatting', () => {
    const { container } = render(
      <SafeMarkdown content={'## Title\n\n- a\n- **b**\n\n| h1 | h2 |\n|---|---|\n| x | y |\n'} />,
    )
    expect(screen.getByRole('heading', { name: 'Title' })).toBeInTheDocument()
    expect(container.querySelectorAll('li')).toHaveLength(2)
    expect(container.querySelector('strong')?.textContent).toBe('b')
    expect(container.querySelectorAll('td')).toHaveLength(2)
  })

  it('does not interpret raw HTML and blocks unsafe links', () => {
    const { container } = render(
      <SafeMarkdown content={'<img src=x onerror=alert(1)>\n\n[bad](javascript:alert(1)) [ok](https://example.com)'} />,
    )
    expect(container.querySelector('img')).toBeNull()
    expect(container.textContent).toContain('<img src=x')
    const links = container.querySelectorAll('a')
    expect(links).toHaveLength(1)
    expect(links[0].getAttribute('href')).toBe('https://example.com')
  })
})

describe('DocumentViewer', () => {
  it('renders html documents in a fully sandboxed iframe', () => {
    const { container } = render(
      <DocumentViewer doc={{ id: 'compliance/a.html', name: 'A', category: 'compliance', filename: 'a.html', file_type: '.html', content_type: 'html', size: 1, modified: 'x', content: '<script>alert(1)</script>' }} />,
    )
    const frame = container.querySelector('iframe')!
    expect(frame.getAttribute('sandbox')).toBe('')
    expect(container.querySelector('script')).toBeNull()
  })
})
