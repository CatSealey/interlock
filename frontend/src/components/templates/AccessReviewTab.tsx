import { Search } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import { useAccessReview } from '@/hooks/useTemplates'
import { DataTable, DownloadControl, NotImplementedNote } from './shared'
import { errorMessage } from './utils'

export function AccessReviewTab() {
  const review = useAccessReview()
  if (review.isLoading) return <LoadingState />
  if (review.error || !review.data) {
    return <ErrorState message={errorMessage(review.error, 'Failed to load the access review program')} />
  }
  return (
    <StandardCard
      title="Quarterly Access Review Program"
      subtitle="Review checklist for each quarterly access review cycle"
      icon={<Search size={20} />}
      extra={
        <DownloadControl label="Export checklist (CSV)" target={() => ({ kind: 'access-review' })} />
      }
    >
      <div className="space-y-6">
        <DataTable columns={['Category', 'Checklist Item', 'Review Owner', 'Target']}>
          {review.data.checklist.map((c) => (
            <tr key={`${c.category}-${c.item}`}>
              <td className="px-4 py-3 font-bold dark:text-white">{c.category}</td>
              <td className="px-4 py-3">{c.item}</td>
              <td className="px-4 py-3">{c.owner}</td>
              <td className="px-4 py-3">{c.target}</td>
            </tr>
          ))}
        </DataTable>
        {!review.data.progress_implemented && (
          <NotImplementedNote>
            {review.data.progress_note} Reminders and overdue alerts are likewise not yet implemented.
          </NotImplementedNote>
        )}
      </div>
    </StandardCard>
  )
}
