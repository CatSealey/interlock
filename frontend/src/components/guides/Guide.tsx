import { BookOpen } from 'lucide-react'
import { useGuide } from '@/hooks/useKnowledgeBase'
import { SafeMarkdown } from '@/components/knowledge-base/SafeMarkdown'

interface GuideProps {
  /** Guide file stem under src/domain/documentation/guides, e.g. "rbac_governance_guide". */
  guideId: string
  /** When false nothing is rendered or fetched. */
  show?: boolean
  className?: string
}

/**
 * Per-page guide sidebar (equivalent of `render_guide_sidebar`).
 *
 * Usage:
 *   <Guide guideId="rbac_governance_guide" show={showGuide} />
 * Place it in a column beside the page content (e.g. `lg:w-2/5`); it scrolls
 * internally. If the guide does not exist it shows "Guide not found".
 */
export function Guide({ guideId, show = true, className = '' }: GuideProps) {
  const { data, isLoading, isError } = useGuide(guideId, show)
  if (!show) return null
  return (
    <aside aria-label="Guide" className={`text-sm ${className}`}>
      <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-slate-500 mb-2">
        <BookOpen size={14} /> Guide
      </div>
      <div className="max-h-[600px] overflow-y-auto pr-2">
        {isLoading && <p className="text-slate-500">Loading guide...</p>}
        {isError && <p className="text-slate-500">Guide not found</p>}
        {data && (
          <>
            {data.title && <h2 className="text-xl font-bold mb-2 text-slate-900 dark:text-white">{data.title}</h2>}
            <SafeMarkdown content={data.content} />
          </>
        )}
      </div>
    </aside>
  )
}
