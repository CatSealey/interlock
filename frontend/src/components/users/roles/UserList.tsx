import { Search, User as UserIcon, Loader2 } from 'lucide-react'
import { User } from '@/models/User'
import { useProviderName } from '@/hooks/useProvider'

interface UserListProps {
  users: User[] | undefined
  isLoading: boolean
  searchQuery: string
  setSearchQuery: (query: string) => void
  selectedUserName: string | null
  onSelectUser: (userName: string) => void
}

export default function UserList({
  users,
  isLoading,
  searchQuery,
  setSearchQuery,
  selectedUserName,
  onSelectUser,
}: UserListProps) {
  const providerName = useProviderName()
  const filteredUsers = users?.filter((u) =>
    u.userName.toLowerCase().includes(searchQuery.toLowerCase()) ||
  (u.email || '').toLowerCase().includes(searchQuery.toLowerCase())
  )

  return (
    <div className="w-80 flex-shrink-0 bg-white dark:bg-slate-800 rounded-2xl shadow-sm border border-slate-100 dark:border-slate-700 flex flex-col overflow-hidden">
      <div className="p-4 border-b border-slate-50 dark:border-slate-700/50 text-slate-900 dark:text-white">
        <div className="relative mb-0">
          <Search
            className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            size={16}
          />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder={`Search ${providerName} users...`}
            className="w-full pl-9 pr-4 py-2 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl text-sm outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white transition-all"
          />
        </div>
      </div>

      <div className="flex-1 overflow-y-auto">
        {isLoading ? (
          <div className="flex justify-center p-8">
            <Loader2 size={24} className="animate-spin text-primary-500" />
          </div>
        ) : filteredUsers?.length === 0 ? (
          <div className="p-8 text-center text-sm text-slate-500">
      No users found.
          </div>
        ) : (
          filteredUsers?.map((user) => (
            <button
              key={user.userName}
              onClick={() => onSelectUser(user.userName)}
              className={`w-full p-4 text-left hover:bg-slate-50 dark:hover:bg-slate-750 transition-colors border-b border-slate-50 dark:border-slate-700 ${selectedUserName === user.userName
                ? 'bg-primary-50/50 dark:bg-primary-900/10 border-l-4 border-l-primary-500'
                : ''
              }`}
            >
              <div className="flex items-center gap-3">
                <div
                  className={`p-2 rounded-lg ${user.isEnabled
                    ? 'bg-emerald-50 dark:bg-emerald-900/20 text-emerald-600'
                    : 'bg-slate-100 dark:bg-slate-800 text-slate-400'
                  }`}
                >
                  <UserIcon size={16} />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="font-bold text-sm dark:text-white truncate">
                    {user.userName}
                  </p>
                  <p className="text-[10px] text-slate-400 truncate tracking-tight">
                    {user.email || 'No email set'}
                  </p>
                </div>
              </div>
            </button>
          ))
        )}
      </div>
    </div>
  )
}
