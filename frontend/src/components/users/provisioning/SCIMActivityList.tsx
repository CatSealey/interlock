import { Hash, User } from 'lucide-react'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import type { SCIMSummary, SCIMActivityResponse } from '@/types/user'

interface SCIMActivityListProps {
  scimData?: SCIMSummary
}

export function SCIMActivityList({ scimData }: SCIMActivityListProps) {
  return (
    <Card
      title="Recent Sync Activity"
      icon={<Hash size={20} />}
      iconColor="text-indigo-600"
      noPadding
    >
      <div className="divide-y divide-slate-50 dark:divide-slate-800">
        {scimData?.recent_activity?.slice(0, 5).map((activity: SCIMActivityResponse) => (
          <div
            key={activity.id}
            className="p-4 flex items-center justify-between hover:bg-slate-50 dark:hover:bg-slate-900 transition-colors"
          >
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 bg-slate-100 dark:bg-slate-800 rounded-full flex items-center justify-center text-slate-500">
                <User size={14} />
              </div>
              <div>
                <p className="text-sm font-bold dark:text-white uppercase tracking-tight">
                  {activity.user_name}
                </p>
                <p className="text-[10px] text-slate-500 uppercase">{activity.event_type}</p>
              </div>
            </div>
            <div className="text-right">
              <Badge variant={activity.status === 'SUCCESS' ? 'success' : 'danger'} size="sm">
                {activity.status}
              </Badge>
              <p className="text-[10px] text-slate-400 mt-1">
                {new Date(activity.timestamp).toLocaleTimeString()}
              </p>
            </div>
          </div>
        ))}
        {(!scimData?.recent_activity || scimData.recent_activity.length === 0) && (
          <div className="p-8 text-center text-slate-500">
            <p className="text-sm">No recent sync activity found</p>
          </div>
        )}
      </div>
    </Card>
  )
}
