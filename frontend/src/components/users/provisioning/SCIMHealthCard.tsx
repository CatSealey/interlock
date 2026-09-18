import { CheckCircle, Clock } from 'lucide-react'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import type { SCIMSummary } from '@/types/user'

interface SCIMHealthCardProps {
  scimData?: SCIMSummary
}

export function SCIMHealthCard({ scimData }: SCIMHealthCardProps) {
  const isSCIMEnabled = scimData?.status?.is_enabled

  return (
    <Card
      title="SCIM Synchronization Health"
      subtitle="Real-time status of identity provider bindings"
      icon={<Clock size={20} />}
      iconColor="text-blue-600"
    >
      <div className="space-y-4">
        <div className="flex items-center justify-between p-4 bg-slate-50 dark:bg-slate-900 rounded-xl border border-slate-100 dark:border-slate-800">
          <div className="flex items-center gap-3">
            <div
              className={`p-2 rounded-lg ${isSCIMEnabled ? 'bg-emerald-100 text-emerald-600' : 'bg-slate-200 text-slate-500'
              }`}
            >
              <CheckCircle size={20} />
            </div>
            <div>
              <p className="font-bold dark:text-white">Connection Status</p>
              <p className="text-xs text-slate-500">Snowflake SCIM API v2</p>
            </div>
          </div>
          <Badge variant={isSCIMEnabled ? 'success' : 'slate'}>
            {isSCIMEnabled ? 'Stable' : 'Disabled'}
          </Badge>
        </div>

        {isSCIMEnabled && scimData?.health && (
          <div className="grid grid-cols-2 gap-4">
            <div className="p-4 bg-slate-50 dark:bg-slate-900 rounded-xl border border-slate-100 dark:border-slate-800">
              <p className="text-xs text-slate-500 uppercase font-black mb-1">Users Syncing</p>
              <p className="text-2xl font-bold dark:text-white">{scimData.health.users_syncing}</p>
            </div>
            <div className="p-4 bg-slate-50 dark:bg-slate-900 rounded-xl border border-slate-100 dark:border-slate-800">
              <p className="text-xs text-slate-500 uppercase font-black mb-1">Active Mappings</p>
              <p className="text-2xl font-bold dark:text-white">{scimData.health.group_mappings}</p>
            </div>
          </div>
        )}
      </div>
    </Card>
  )
}
