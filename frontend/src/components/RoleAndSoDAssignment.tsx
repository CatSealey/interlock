import React, { useState } from 'react'
import { Shield, Users, Activity, Loader } from 'lucide-react'
import { useUsers } from '@/hooks/useUser'
import { useRoles, useGrantRole } from '@/hooks/useRBAC'
import UserList from './rbac/UserList'
import UserProfile from './rbac/UserProfile'
import RoleOrchard from './rbac/RoleOrchard'
import ComplianceStatus from './rbac/ComplianceStatus'
import JitModal from './rbac/JitModal'
import SoDConflictModal from './rbac/SoDConflictModal'

const RoleAndSoDAssignment: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedUserName, setSelectedUserName] = useState<string | null>(null)
  const [showSoDConflict, setShowSoDConflict] = useState(false)
  const [showJitModal, setShowJitModal] = useState(false)
  const [jitDuration, setJitDuration] = useState('2')
  const [jitReason, setJitReason] = useState('')
  const [jitTicket, setJitTicket] = useState('')

  const { data: users, isLoading: usersLoading } = useUsers()
  const { data: roles, isLoading: rolesLoading } = useRoles()
  const grantRole = useGrantRole()

  const selectedUser = users?.find((u) => u.userName === selectedUserName)

  const handleAssignRole = async (roleName: string) => {
    if (!selectedUserName) return

    try {
      const response = await grantRole.mutateAsync({
        role_name: roleName,
        grantee_type: 'USER',
        grantee_name: selectedUserName,
        binding_reason: 'Manual assignment via Security Studio',
      })

      if (!response.success && response.errors?.some((e) => e.includes('SoD'))) {
        setShowSoDConflict(true)
      }
    } catch (error: any) {
      console.error('Grant failed:', error)
      const detail = error.response?.data?.detail
      if (typeof detail === 'string' && detail.includes('SoD')) {
        setShowSoDConflict(true)
      }
    }
  }

  const handleJitGrant = async () => {
    if (!selectedUserName || !jitReason) return

    try {
      await grantRole.mutateAsync({
        role_name: 'TEMPORARY_ELEVATED_ROLE',
        grantee_type: 'USER',
        grantee_name: selectedUserName,
        binding_reason: `JIT Access: ${jitReason} (Ticket: ${jitTicket})`,
      })
      setShowJitModal(false)
      setJitReason('')
      setJitTicket('')
    } catch (error) {
      console.error('Failed to grant JIT access')
    }
  }

  return (
    <div className="flex flex-col md:flex-row gap-8 min-h-[700px] h-[calc(100vh-200px)] animate-in fade-in duration-500">
      {/* Search & List Panel */}
      <div className="w-full md:w-80 flex flex-col space-y-4">
        <div className="flex items-center justify-between px-1">
          <div className="flex items-center space-x-2 text-primary-600">
            <Users size={18} />
            <span className="text-xs font-black uppercase tracking-[0.2em]">Identity Catalog</span>
          </div>
          {usersLoading && <Loader size={14} className="animate-spin text-slate-400" />}
        </div>

        <UserList
          users={users}
          isLoading={usersLoading}
          searchQuery={searchQuery}
          setSearchQuery={setSearchQuery}
          selectedUserName={selectedUserName}
          onSelectUser={setSelectedUserName}
        />

        <div className="p-4 bg-slate-50 dark:bg-slate-900/50 rounded-2xl border border-slate-200 dark:border-slate-800">
          <div className="flex items-center space-x-2 text-slate-400 mb-2">
            <Activity size={14} />
            <span className="text-[10px] font-black uppercase tracking-widest">Active Policies</span>
          </div>
          <p className="text-[10px] text-slate-500 font-medium leading-relaxed">
            Real-time enforcement of Separation of Duties (SoD) and JIT governance policies.
          </p>
        </div>
      </div>

      {/* Main Orchestration Area */}
      <div className="flex-1 overflow-y-auto custom-scrollbar">
        {!selectedUser ? (
          <div className="h-full bg-white dark:bg-slate-950 rounded-[2.5rem] border border-slate-200 dark:border-slate-800 flex flex-col items-center justify-center p-12 text-center shadow-xl shadow-slate-200/50 dark:shadow-none">
            <div className="w-24 h-24 bg-primary-50 dark:bg-primary-900/10 rounded-[2rem] flex items-center justify-center mb-8 rotate-3 hover:rotate-0 transition-transform duration-500 ease-out">
              <Shield size={48} className="text-primary-500" />
            </div>
            <h3 className="text-3xl font-black text-slate-900 dark:text-white mb-4 tracking-tighter">
              Orchestration Studio.
            </h3>
            <p className="text-sm text-slate-500 max-w-sm mx-auto font-medium leading-relaxed">
              Select an identity from the catalog to begin role synthesis,
              governance auditing, and JIT elevation.
            </p>
            <div className="mt-8 flex items-center space-x-2 text-[10px] font-black text-slate-400 uppercase tracking-widest">
              <span>Secure Session Established</span>
              <div className="w-1 h-1 bg-slate-300 rounded-full"></div>
              <span>Ready for commands</span>
            </div>
          </div>
        ) : (
          <div className="animate-in fade-in slide-in-from-right-8 duration-700 space-y-8 pb-12">
            <UserProfile
              user={selectedUser}
              onRequestJit={() => setShowJitModal(true)}
            />

            <div className="grid grid-cols-1 xl:grid-cols-2 gap-8">
              <RoleOrchard
                roles={roles}
                isLoading={rolesLoading}
                onGrantRole={handleAssignRole}
              />
              <ComplianceStatus user={selectedUser} />
            </div>
          </div>
        )}
      </div>

      {/* Modals */}
      <JitModal
        isOpen={showJitModal}
        onClose={() => setShowJitModal(false)}
        onConfirm={handleJitGrant}
        duration={jitDuration}
        setDuration={setJitDuration}
        reason={jitReason}
        setReason={setJitReason}
        ticket={jitTicket}
        setTicket={setJitTicket}
      />

      <SoDConflictModal
        isOpen={showSoDConflict}
        onClose={() => setShowSoDConflict(false)}
        userName={selectedUserName}
      />
    </div>
  )
}

export default RoleAndSoDAssignment

