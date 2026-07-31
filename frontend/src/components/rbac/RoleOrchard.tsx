import { Database, Loader2 } from 'lucide-react'
import type { RBACRole } from '@/models/RBACRole'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'

interface RoleOrchardProps {
  roles: RBACRole[] | undefined
  isLoading: boolean
  onGrantRole: (roleName: string) => void
}

export default function RoleOrchard({
  roles,
  isLoading,
  onGrantRole,
}: RoleOrchardProps) {
  return (
  <Card
      title="Functional Role Orchard"
      subtitle="Account Roles Portfolio"
      icon={<Database size={20} />}
      className="h-full"
      extra={<Badge variant="primary" size="sm">Available</Badge>}
  >
      <div className="space-y-2 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
    {isLoading ? (
          <div className="flex justify-center p-8">
      <Loader2 size={24} className="animate-spin text-primary-500" />
          </div>
    ) : (
          roles?.map((role) => (
      <div
              key={role.name}
              className="group p-3 bg-slate-50 dark:bg-slate-900 hover:bg-primary-50 dark:hover:bg-primary-900/10 rounded-xl border border-slate-100 dark:border-slate-800 flex justify-between items-center transition-all"
      >
              <div>
        <span className="text-sm font-black dark:text-white uppercase tracking-tight">
                  {role.name}
        </span>
        <p className="text-[10px] text-slate-400 tracking-tighter">
                  {role.scope || 'ACCOUNT'}
        </p>
              </div>
              <Button
        onClick={() => onGrantRole(role.name)}
        variant="ghost"
        size="sm"
        className="opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap"
              >
        GRANT
              </Button>
      </div>
          ))
    )}
      </div>
  </Card>
  )
}
