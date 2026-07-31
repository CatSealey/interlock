import { useState } from 'react'
import { Plus, Building, Search, Users, ExternalLink, Clock, ShieldCheck, Share2 } from 'lucide-react'
import { useUsers, useUserPartners } from '@/hooks/useUser'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Badge } from '@/components/ui/Badge'
import { Table } from '@/components/ui/Table'
import type { PartnerAccessResponse } from '@/types/user'
import { User } from '@/models/User'

export default function PartnerAccess() {
        const [selectedUserName, setSelectedUserName] = useState<string | null>(null)
        const [searchQuery, setSearchQuery] = useState('')
        const { data: users } = useUsers()
        const { data: partners, isLoading: partnersLoading } = useUserPartners(selectedUserName || '')

        const filteredUsers = users?.filter((u: User) =>
        (u.userName.toLowerCase().includes(searchQuery.toLowerCase()) ||
                (u.email || '').toLowerCase().includes(searchQuery.toLowerCase()))
        ).slice(0, 5)

        return (
                <div className="space-y-8">
                        <Card
                                title="Partner & Contractor Access"
                                subtitle="Global sharing and managed account orchestration"
                                icon={<Building size={20} />}
                                iconColor="text-indigo-600"
                        >
                                <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
                                        <div className="flex-1 max-w-md relative">
                                                <Input
                                                        placeholder="Search partner users..."
                                                        icon={<Search size={18} />}
                                                        value={searchQuery}
                                                        onChange={(e: React.ChangeEvent<HTMLInputElement>) => setSearchQuery(e.target.value)}
                                                />
                                                {searchQuery && filteredUsers && filteredUsers.length > 0 && (
                                                        <div className="absolute top-full left-0 right-0 mt-2 bg-white dark:bg-slate-800 border border-slate-100 dark:border-slate-700 rounded-xl shadow-xl z-20 overflow-hidden">
                                                                {filteredUsers.map((user: User) => (
                                                                        <button
                                                                                key={user.userName}
                                                                                onClick={() => {
                                                                                        setSelectedUserName(user.userName)
                                                                                        setSearchQuery('')
                                                                                }}
                                                                                className="w-full text-left px-4 py-3 hover:bg-slate-50 dark:hover:bg-slate-900 flex flex-col border-b border-slate-50 dark:border-slate-800 last:border-0"
                                                                        >
                                                                                <span className="font-bold dark:text-white">{user.userName}</span>
                                                                                <span className="text-[10px] text-slate-500">{user.email}</span>
                                                                        </button>
                                                                ))}
                                                        </div>
                                                )}
                                        </div>
                                        <Button variant="primary" icon={<Plus size={18} />}>
                                                Invite Partner
                                        </Button>
                                </div>
                        </Card>

                        {!selectedUserName ? (
                                <Card className="flex flex-col items-center justify-center p-12 text-center border-dashed">
                                        <div className="w-20 h-20 bg-slate-50 dark:bg-slate-900 rounded-2xl flex items-center justify-center border border-slate-200 dark:border-slate-700 mb-6 shadow-sm">
                                                <Users size={40} className="text-slate-300" />
                                        </div>
                                        <h4 className="text-xl font-bold dark:text-white mb-2">Select a user to audit partner access</h4>
                                        <p className="text-sm text-slate-500 max-w-sm">
                                                Manage external credentials, data sharing permissions, and account expiration for third-party contractors and partner organizations.
                                        </p>
                                </Card>
                        ) : partnersLoading ? (
                                <Card className="flex flex-col items-center justify-center p-24">
                                        <div className="animate-spin text-indigo-500 mb-4">
                                                <Users size={48} />
                                        </div>
                                        <p className="text-sm font-black text-slate-400 uppercase tracking-widest">Loading Partnerships...</p>
                                </Card>
                        ) : (
                                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                                        <div className="lg:col-span-2 space-y-6">
                                                <Card
                                                        title={`${selectedUserName}'s Partnerships`}
                                                        icon={<ShieldCheck size={20} />}
                                                        noPadding
                                                >
                                                        <Table<PartnerAccessResponse>
                                                                data={partners || []}
                                                                keyExtractor={(p: PartnerAccessResponse) => p.partner_id}
                                                                emptyMessage="No active partnerships found for this user."
                                                                columns={[
                                                                        {
                                                                                header: 'Partner',
                                                                                accessorKey: 'partner_name',
                                                                                render: (val: any) => (
                                                                                        <div className="flex items-center gap-2">
                                                                                                <div className="w-6 h-6 bg-indigo-50 dark:bg-indigo-900/20 rounded flex items-center justify-center text-indigo-600">
                                                                                                        <Building size={12} />
                                                                                                </div>
                                                                                                <span className="font-bold">{val}</span>
                                                                                        </div>
                                                                                )
                                                                        },
                                                                        {
                                                                                header: 'Type',
                                                                                accessorKey: 'partner_type',
                                                                                render: (val: any) => <Badge variant="slate" size="sm">{val}</Badge>
                                                                        },
                                                                        {
                                                                                header: 'Status',
                                                                                accessorKey: 'connection_status',
                                                                                render: (val: any) => (
                                                                                        <Badge variant={val === 'ACTIVE' ? 'success' : 'warning'} size="sm">
                                                                                                {val}
                                                                                        </Badge>
                                                                                )
                                                                        },
                                                                        {
                                                                                header: 'Actions',
                                                                                accessorKey: 'partner_id',
                                                                                render: () => (
                                                                                        <div className="flex gap-2">
                                                                                                <Button variant="ghost" size="sm" icon={<ExternalLink size={14} />} />
                                                                                                <Button variant="ghost" size="sm" className="text-rose-500" icon={<Share2 size={14} />} />
                                                                                        </div>
                                                                                )
                                                                        }
                                                                ]}
                                                        />
                                                </Card>
                                        </div>

                                        <div className="space-y-6">
                                                <Card title="Access Policy" icon={<Clock size={20} />}>
                                                        <div className="space-y-4">
                                                                <div className="p-4 bg-slate-50 dark:bg-slate-900 rounded-xl border border-slate-100 dark:border-slate-800">
                                                                        <p className="text-xs text-slate-500 uppercase font-black mb-1">Session Duration</p>
                                                                        <p className="text-lg font-bold dark:text-white">4 Hours (Rolling)</p>
                                                                </div>
                                                                <div className="p-4 bg-slate-50 dark:bg-slate-900 rounded-xl border border-slate-100 dark:border-slate-800">
                                                                        <p className="text-xs text-slate-500 uppercase font-black mb-1">Auth Requirement</p>
                                                                        <p className="text-lg font-bold dark:text-white">MFA + IP Range</p>
                                                                </div>
                                                                <Button variant="ghost" className="w-full text-xs" size="sm">
                                                                        View Security Policy
                                                                </Button>
                                                        </div>
                                                </Card>
                                        </div>
                                </div>
                        )}
                </div>
        )
}
