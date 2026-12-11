import { Fingerprint, Mail, Building, Clock } from 'lucide-react'
import { User } from '@/models/User'
import { StandardCard } from '@/components/ui/StandardCard'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'

interface UserProfileProps {
  user: User | undefined
  onRequestJit: () => void
}

export default function UserProfile({ user, onRequestJit }: UserProfileProps) {
  if (!user) return null

  return (
    <StandardCard
      title={user.userName}
      subtitle={user.email}
      icon={<Fingerprint size={20} />}
      extra={
        <Badge variant={user.isEnabled ? 'success' : 'danger'}>
          {user.isEnabled ? 'Active' : 'Disabled'}
        </Badge>
      }
    >
      <div className="flex flex-col md:flex-row justify-between gap-6">
        <div className="flex items-start gap-6 text-slate-900 dark:text-white">
          <div className="flex flex-col gap-4">
            <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-sm text-slate-500">
              <span className="flex items-center gap-1.5 font-medium">
                <Mail size={14} className="text-primary-500" /> {user.email || 'N/A'}
              </span>
              <span className="flex items-center gap-1.5 font-medium">
                <Building size={14} className="text-primary-500" /> {user.formattedType}
              </span>
            </div>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <Button
            onClick={onRequestJit}
            variant="primary"
            icon={<Clock size={14} />}
          >
      Request JIT
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-8 pt-8 border-t border-slate-50 dark:border-slate-700/50">
        {[
          { label: 'Pass Auth', value: user.hasPassword ? 'Enabled' : 'Disabled' },
          {
            label: 'Governance Profile',
            value: user.isCompliant ? 'Compliant' : 'Non-Compliant',
            isPrimary: true,
          },
        ].map((item, idx) => (
          <div
            key={idx}
            className="p-4 bg-slate-50 dark:bg-slate-900/50 rounded-xl border border-slate-100 dark:border-slate-800"
          >
            <p className="text-[10px] text-slate-400 uppercase font-black mb-1">
              {item.label}
            </p>
            <p
              className={`text-sm font-bold ${item.isPrimary ? 'text-primary-600' : 'dark:text-white'
              }`}
            >
              {item.value}
            </p>
          </div>
        ))}
      </div>
    </StandardCard>
  )
}
