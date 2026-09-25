import { ChevronLeft, ChevronRight } from 'lucide-react'
import { Button } from '@/components/ui/Button'

interface PaginationProps {
  page: number
  hasMore: boolean
  onPageChange: (page: number) => void
  isFetching?: boolean
}

/**
 * Prev/Next pager for monitoring list panels. There is deliberately no
 * "page X of Y" / total count: the backend avoids a second COUNT(*) query
 * per page (see Page.of in src/domain/core/pagination.py), so all we know
 * is whether another page exists.
 */
export function Pagination({ page, hasMore, onPageChange, isFetching }: PaginationProps) {
  if (page === 1 && !hasMore) {
    return null
  }

  return (
    <div className="flex items-center justify-between px-4 py-3 border-t border-slate-100 dark:border-slate-800">
      <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">
        Page {page}
        {isFetching ? ' · Loading…' : ''}
      </span>
      <div className="flex gap-2">
        <Button
          variant="outline"
          size="sm"
          icon={<ChevronLeft size={14} />}
          disabled={page <= 1}
          onClick={() => onPageChange(page - 1)}
        >
          Prev
        </Button>
        <Button
          variant="outline"
          size="sm"
          iconPlacement="right"
          icon={<ChevronRight size={14} />}
          disabled={!hasMore}
          onClick={() => onPageChange(page + 1)}
        >
          Next
        </Button>
      </div>
    </div>
  )
}
