import { useState } from 'react'
import { Book, Search } from 'lucide-react'
import { StandardCard } from '@/components/ui/StandardCard'
import { Select } from '@/components/ui/Select'
import { EmptyState, ErrorState, LoadingState } from '@/components/monitoring/shared/QueryStates'
import { useRoleRegister } from '@/hooks/useTemplates'
import { DataTable, DownloadControl, NotImplementedNote } from './shared'
import { errorMessage, inputClass } from './utils'

const FORMATS = [
  { label: 'CSV', value: 'csv' },
  { label: 'JSON', value: 'json' },
  { label: 'Markdown', value: 'markdown' },
]

export function RoleRegisterTab() {
  const [scope, setScope] = useState('')
  const [search, setSearch] = useState('')
  const filters = { scope: scope || undefined, search: search || undefined }
  const register = useRoleRegister(filters)
  const [selected, setSelected] = useState<string | null>(null)

  const roles = register.data?.roles ?? []
  const detail = roles.find((r) => r.role_name === selected)

  return (
    <StandardCard
      title="InterLock Role Register"
      subtitle="Live view of all managed roles from the role definitions"
      icon={<Book size={20} />}
      extra={
        <DownloadControl
          label="Export register"
          formats={FORMATS}
          target={(format) => ({ kind: 'role-register', format, filters })}
        />
      }
    >
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="relative md:col-span-2">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={16} />
          <input
            type="text"
            aria-label="Search role name"
            placeholder="Filter roles..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className={`${inputClass} pl-10`}
          />
        </div>
        <Select
          aria-label="Filter by scope"
          value={scope}
          onChange={(e) => setScope(e.target.value)}
          options={[{ label: 'All scopes', value: '' }, ...(register.data?.scopes ?? []).map((s) => ({ label: s, value: s }))]}
        />
      </div>

      {register.isLoading && <LoadingState />}
      {register.error && <ErrorState message={errorMessage(register.error, 'Failed to load the role register')} />}
      {register.data && roles.length === 0 && <EmptyState message="No roles match. Roles appear here once managed roles exist." />}
      {roles.length > 0 && (
        <DataTable columns={['Role Name', 'Scope', 'Business Owner', 'Parent Role', 'Review (days)', 'Status']}>
          {roles.map((r) => (
            <tr
              key={r.role_name}
              onClick={() => setSelected(r.role_name)}
              className="cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-900/40"
            >
              <td className="px-4 py-3 font-bold dark:text-white">{r.role_name}</td>
              <td className="px-4 py-3">{r.role_scope}</td>
              <td className="px-4 py-3">{r.business_owner ?? '-'}</td>
              <td className="px-4 py-3">{r.parent_role ?? '-'}</td>
              <td className="px-4 py-3">{r.review_frequency_days}</td>
              <td className="px-4 py-3 text-[10px] font-bold">{r.is_enabled ? 'ENABLED' : 'DISABLED'}{r.is_bespoke ? ' · BESPOKE' : ''}</td>
            </tr>
          ))}
        </DataTable>
      )}

      <div className="mt-4">
        <NotImplementedNote>
          Approval dates, last/next review dates, assigned user counts and privilege summaries are not
          yet tracked per role, so they are not shown.
        </NotImplementedNote>
      </div>

      {detail && (
        <div className="mt-6 p-4 bg-gray-50 dark:bg-gray-900/50 rounded-xl text-sm space-y-1 dark:text-gray-300">
          <h4 className="font-bold dark:text-white">Role details: {detail.role_name}</h4>
          <p>Scope: {detail.role_scope}{detail.access_level ? ` (${detail.access_level})` : ''}</p>
          <p>Database/Schema: {[detail.database_name, detail.schema_name].filter(Boolean).join('.') || '-'}</p>
          <p>Parent: {detail.parent_role ?? '-'}</p>
          <p>Child roles: {detail.child_roles.length ? detail.child_roles.join(', ') : 'none'}</p>
          <p>Justification: {detail.business_justification ?? '-'}</p>
        </div>
      )}
    </StandardCard>
  )
}
