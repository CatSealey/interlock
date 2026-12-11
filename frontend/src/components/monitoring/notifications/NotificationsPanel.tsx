import { useState } from 'react'
import { Mail, Plus, Send, List } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Table } from '@/components/ui/Table'
import {
  useNotificationChannels,
  useCreateNotificationChannel,
  useTestNotificationChannel,
  useDeliveryLog,
} from '@/hooks/useMonitoring'
import { LoadingState, ErrorState } from '../shared/QueryStates'
import type { NotificationChannelDTO } from '@/types/monitoring'

const SEVERITY_OPTIONS = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']

export function NotificationsPanel() {
  const { data: channels = [], isLoading, error } = useNotificationChannels()
  const createChannel = useCreateNotificationChannel()
  const testChannel = useTestNotificationChannel()
  const [showForm, setShowForm] = useState(false)
  const [channelType, setChannelType] = useState('SLACK')
  const [endpointUrl, setEndpointUrl] = useState('')
  const [minSeverity, setMinSeverity] = useState('MEDIUM')
  const [categories, setCategories] = useState('')
  const [logChannel, setLogChannel] = useState<string | null>(null)
  const { data: deliveryLog = [], isLoading: logLoading } = useDeliveryLog(logChannel)

  const handleCreate = () => {
    createChannel.mutate(
      {
        channel_type: channelType,
        endpoint_url: endpointUrl,
        min_severity: minSeverity,
        subscribed_categories: categories.split(',').map((cat) => cat.trim()).filter(Boolean),
      },
      {
        onSuccess: () => {
          setShowForm(false)
          setEndpointUrl('')
          setCategories('')
        },
      },
    )
  }

  const columns = [
    { header: 'Type', accessorKey: 'type' },
    { header: 'Endpoint', accessorKey: 'endpoint_url', className: 'text-xs font-mono' },
    { header: 'Min Severity', accessorKey: 'min_severity' },
    {
      header: 'Categories',
      accessorKey: 'subscribed_categories',
      render: (value: string[]) => value.join(', ') || '—',
    },
    {
      header: 'Status',
      accessorKey: 'status',
      render: (value: string) => (
        <span className={`px-2 py-1 rounded text-[10px] font-bold uppercase ${value === 'ACTIVE' ? 'bg-emerald-100 text-emerald-700' : 'bg-gray-100 text-gray-700'}`}>
          {value}
        </span>
      ),
    },
    {
      header: 'Actions',
      accessorKey: 'channel_id',
      render: (value: string) => (
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            icon={<Send size={14} />}
            isLoading={testChannel.isPending && testChannel.variables === value}
            onClick={() => testChannel.mutate(value)}
          >
            Test
          </Button>
          <Button variant="ghost" size="sm" icon={<List size={14} />} onClick={() => setLogChannel(value)}>
            Log
          </Button>
        </div>
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <StandardCard
        title="Notification Channels"
        subtitle="Configure webhook integrations for governance alerting"
        icon={<Mail size={20} />}
        extra={
          <Button variant="primary" size="sm" icon={<Plus size={16} />} onClick={() => setShowForm((value) => !value)}>
            {showForm ? 'Close' : 'Add Channel'}
          </Button>
        }
        noPadding
      >
        {showForm && (
          <div className="p-6 border-b border-gray-100 dark:border-gray-800 space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">Channel Type</label>
                <select
                  value={channelType}
                  onChange={(event) => setChannelType(event.target.value)}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800"
                >
                  <option value="SLACK">Slack</option>
                  <option value="TEAMS">Teams</option>
                  <option value="GENERIC_WEBHOOK">Generic Webhook</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">Min Severity</label>
                <select
                  value={minSeverity}
                  onChange={(event) => setMinSeverity(event.target.value)}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800"
                >
                  {SEVERITY_OPTIONS.map((sev) => (
                    <option key={sev} value={sev}>
                      {sev}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <div>
              <label className="block text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">Endpoint URL</label>
              <input
                type="text"
                value={endpointUrl}
                onChange={(event) => setEndpointUrl(event.target.value)}
                placeholder="https://hooks.slack.com/services/..."
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-gray-500 uppercase tracking-widest mb-1">
                Subscribed Categories (comma-separated)
              </label>
              <input
                type="text"
                value={categories}
                onChange={(event) => setCategories(event.target.value)}
                placeholder="RBAC_DRIFT, TRUST_CENTER"
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800"
              />
            </div>
            <Button variant="primary" isLoading={createChannel.isPending} onClick={handleCreate}>
              Create Channel
            </Button>
            {createChannel.isError && <ErrorState message="Failed to create notification channel" />}
          </div>
        )}

        {isLoading ? (
          <LoadingState />
        ) : error ? (
          <ErrorState message="Failed to fetch notification channels" />
        ) : (
          <Table
            data={channels}
            columns={columns}
            keyExtractor={(item: NotificationChannelDTO) => item.channel_id}
            emptyMessage="No notification channels configured."
          />
        )}
      </StandardCard>

      {logChannel && (
        <StandardCard
          title={`Delivery Log: ${logChannel}`}
          icon={<List size={20} />}
          extra={
            <Button variant="ghost" size="sm" onClick={() => setLogChannel(null)}>
              Close
            </Button>
          }
        >
          {logLoading ? (
            <LoadingState />
          ) : deliveryLog.length === 0 ? (
            <p className="text-sm text-gray-500">No delivery attempts recorded.</p>
          ) : (
            <ul className="space-y-2">
              {deliveryLog.map((attempt) => (
                <li key={attempt.attempt_id} className="p-3 bg-gray-50 dark:bg-gray-900 rounded-lg border border-gray-100 dark:border-gray-800 text-xs">
                  <span className="font-bold">{attempt.status}</span> — attempt #{attempt.attempt_number} at {attempt.attempted_at}
                  {attempt.error_message && <span className="text-rose-500"> — {attempt.error_message}</span>}
                </li>
              ))}
            </ul>
          )}
        </StandardCard>
      )}
    </div>
  )
}
