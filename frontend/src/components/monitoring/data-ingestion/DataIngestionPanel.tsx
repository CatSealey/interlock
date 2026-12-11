import { useState } from 'react'
import { Download } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Table } from '@/components/ui/Table'
import { usePipes, useRefreshPipe, usePausePipe, useResumePipe } from '@/hooks/useMonitoring'
import { LoadingState, ErrorState } from '../shared/QueryStates'
import { Pagination } from '../shared/Pagination'
import type { PipeStatusDTO } from '@/types/monitoring'

export function DataIngestionPanel() {
  const [page, setPage] = useState(1)
  const { data, isLoading, isFetching, error } = usePipes(undefined, page)
  const pipes = data?.items ?? []
  const refreshPipe = useRefreshPipe()
  const pausePipe = usePausePipe()
  const resumePipe = useResumePipe()

  const running = pipes.filter((pipe) => pipe.status === 'RUNNING').length
  const errored = pipes.filter((pipe) => pipe.error_count_24h > 0).length

  const columns = [
    { header: 'Pipe', accessorKey: 'pipe_name', className: 'font-bold text-slate-900 dark:text-white' },
    {
      header: 'Status',
      accessorKey: 'status',
      render: (value: string) => (
        <span
          className={`px-2 py-1 rounded text-[10px] font-bold uppercase ${
            value === 'RUNNING' ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'
          }`}
        >
          {value}
        </span>
      ),
    },
    { header: 'Failed File', accessorKey: 'failed_file', className: 'text-xs font-mono' },
    { header: 'Error', accessorKey: 'error_message', className: 'text-xs text-rose-500' },
    { header: 'Errors (24h)', accessorKey: 'error_count_24h' },
    {
      header: 'Actions',
      accessorKey: 'pipe_name',
      render: (value: string) => (
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            isLoading={refreshPipe.isPending && refreshPipe.variables === value}
            onClick={() => refreshPipe.mutate(value)}
          >
            Refresh
          </Button>
          <Button
            variant="outline"
            size="sm"
            isLoading={pausePipe.isPending && pausePipe.variables === value}
            onClick={() => pausePipe.mutate(value)}
          >
            Pause
          </Button>
          <Button
            variant="primary"
            size="sm"
            isLoading={resumePipe.isPending && resumePipe.variables === value}
            onClick={() => resumePipe.mutate(value)}
          >
            Resume
          </Button>
        </div>
      ),
    },
  ]

  return (
    <StandardCard title="Data Ingestion" subtitle="Snowpipe fleet status" icon={<Download size={20} />} noPadding>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 p-6">
        <div className="p-6 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-100 dark:border-gray-800">
          <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Pipes (page {page})</p>
          <p className="text-3xl font-bold dark:text-white">{pipes.length}</p>
        </div>
        <div className="p-6 bg-emerald-50 dark:bg-emerald-900/20 rounded-2xl border border-emerald-100 dark:border-emerald-900/30">
          <p className="text-[10px] font-bold text-emerald-600 uppercase tracking-widest mb-1">Running</p>
          <p className="text-3xl font-bold text-emerald-700 dark:text-emerald-500">{running}</p>
        </div>
        <div className="p-6 bg-rose-50 dark:bg-rose-900/20 rounded-2xl border border-rose-100 dark:border-rose-900/30">
          <p className="text-[10px] font-bold text-rose-600 uppercase tracking-widest mb-1">With Errors</p>
          <p className="text-3xl font-bold text-rose-700 dark:text-rose-500">{errored}</p>
        </div>
      </div>

      {isLoading ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message="Failed to fetch the ingestion fleet" />
      ) : (
        <>
          <Table data={pipes} columns={columns} keyExtractor={(item: PipeStatusDTO) => item.pipe_name} emptyMessage="No pipes found." />
          <Pagination
            page={page}
            hasMore={data?.hasMore ?? false}
            onPageChange={setPage}
            isFetching={isFetching}
          />
        </>
      )}
    </StandardCard>
  )
}
