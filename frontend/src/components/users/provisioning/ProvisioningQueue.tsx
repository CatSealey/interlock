import { useState } from 'react'
import { CheckCircle2, ListChecks, Play } from 'lucide-react'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Table } from '@/components/ui/Table'
import {
  useApproveProvisioningRequest,
  useExecuteProvisioningRequest,
  useProvisioningRequests,
} from '@/hooks/useProvisioning'
import type { ProvisioningRequest } from '@/types/user-governance'
import { describeApiError } from '@/utils/apiError'

const STATUS_VARIANTS: Record<string, 'success' | 'warning' | 'danger' | 'info' | 'slate'> = {
  EXECUTED: 'success',
  APPROVED: 'info',
  STAGED_FOR_EXECUTION: 'warning',
  FAILED: 'danger',
}

/** The staged provisioning queue with its approval and execution actions. */
export function ProvisioningQueue() {
  const { data: requests, isLoading } = useProvisioningRequests()
  const approve = useApproveProvisioningRequest()
  const execute = useExecuteProvisioningRequest()
  const [approver, setApprover] = useState('')
  const [error, setError] = useState<string | null>(null)

  const handleApprove = async (requestId: string) => {
    if (!approver) {
      setError('Enter the approver identity before approving.')
      return
    }
    setError(null)
    try {
      await approve.mutateAsync({ requestId, approver })
    } catch (approvalError) {
      setError(describeApiError(approvalError))
    }
  }

  const handleExecute = async (requestId: string) => {
    setError(null)
    try {
      await execute.mutateAsync(requestId)
    } catch (executionError) {
      setError(describeApiError(executionError))
    }
  }

  return (
    <Card
      title="Provisioning Queue"
      subtitle="Staged identities awaiting approval or execution"
      icon={<ListChecks size={20} />}
      noPadding
      extra={
        <div className="w-56">
          <Input
            placeholder="Approver identity"
            value={approver}
            onChange={(event) => setApprover(event.target.value)}
          />
        </div>
      }
    >
      {error && (
        <p className="px-6 pt-4 text-xs font-bold text-rose-600">{error}</p>
      )}
      <Table<ProvisioningRequest>
        data={requests || []}
        keyExtractor={(request) => request.request_id}
        emptyMessage={isLoading ? 'Loading queue...' : 'No staged provisioning requests.'}
        columns={[
          {
            header: 'Identity',
            accessorKey: 'user_name',
            render: (_value, request) => (
              <div className="flex flex-col">
                <span className="font-bold dark:text-white">{request.user_name}</span>
                <span className="text-[10px] text-slate-500">{request.email}</span>
              </div>
            ),
          },
          {
            header: 'Type',
            accessorKey: 'identity_type',
            render: (value) => (
              <Badge variant="slate" size="sm">
                {String(value)}
              </Badge>
            ),
          },
          {
            header: 'Status',
            accessorKey: 'provisioning_status',
            render: (value) => (
              <Badge variant={STATUS_VARIANTS[String(value)] || 'slate'} size="sm">
                {String(value).replace(/_/g, ' ')}
              </Badge>
            ),
          },
          {
            header: 'Approvals',
            accessorKey: 'approvals',
            render: (_value, request) => (
              <span className="text-xs font-bold text-slate-500">
                {request.approvals.length > 0 ? request.approvals.join(', ') : 'none'}
              </span>
            ),
          },
          {
            header: 'Actions',
            accessorKey: 'request_id',
            render: (_value, request) => (
              <div className="flex gap-2">
                <Button
                  variant="ghost"
                  size="sm"
                  icon={<CheckCircle2 size={14} />}
                  isLoading={approve.isPending}
                  disabled={request.provisioning_status === 'EXECUTED'}
                  onClick={() => handleApprove(request.request_id)}
                >
                  Approve
                </Button>
                <Button
                  variant="primary"
                  size="sm"
                  icon={<Play size={14} />}
                  isLoading={execute.isPending}
                  disabled={request.provisioning_status === 'EXECUTED'}
                  onClick={() => handleExecute(request.request_id)}
                >
                  Execute
                </Button>
              </div>
            ),
          },
        ]}
      />
    </Card>
  )
}
