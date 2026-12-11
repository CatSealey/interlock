import { SafeMarkdown } from './SafeMarkdown'
import type { DocumentDetail } from '@/types/knowledge-base'

/**
 * Renders a document body safely.
 * - markdown: SafeMarkdown (no raw HTML interpretation)
 * - html: sandboxed iframe with an empty `sandbox` attribute (no scripts,
 *   no same-origin access, no forms/popups)
 * - text/pdf: preformatted text
 */
export function DocumentViewer({ doc }: { doc: DocumentDetail }) {
  if (doc.content_type === 'markdown') return <SafeMarkdown content={doc.content} />
  if (doc.content_type === 'html') {
    return (
      <iframe
        title={doc.name}
        sandbox=""
        srcDoc={doc.content}
        className="w-full h-[600px] bg-white rounded-lg border border-slate-200"
      />
    )
  }
  return <pre className="whitespace-pre-wrap text-sm">{doc.content}</pre>
}
