import React, { useState } from 'react';
import { Share2, Plus, ExternalLink, ShieldCheck, Clock, Users, Loader2, Building, Search } from 'lucide-react';
import { useUsers, useUserPartners } from '@/hooks/useUser';

const PartnerAccess: React.FC = () => {
    const [selectedUserName, setSelectedUserName] = useState<string | null>(null);
    const [searchQuery, setSearchQuery] = useState('');
    const { data: users } = useUsers();
    const { data: partners, isLoading: partnersLoading } = useUserPartners(selectedUserName || '');

    const filteredUsers = users?.filter(u =>
    (u.user_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        u.email.toLowerCase().includes(searchQuery.toLowerCase()))
    ).slice(0, 5);

    return (
        <div className="space-y-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
                    <div className="flex items-center gap-3">
                        <div className="p-2 bg-indigo-50 dark:bg-indigo-900/30 rounded-lg text-indigo-600">
                            <Building size={24} />
                        </div>
                        <div>
                            <h3 className="text-xl font-bold dark:text-white">
                                Partner & Contractor Access
                            </h3>
                            <p className="text-sm text-gray-500">
                                Global sharing and managed account orchestration
                            </p>
                        </div>
                    </div>

                    <div className="flex gap-4 relative">
                        <div className="relative">
                            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={18} />
                            <input
                                type="text"
                                value={searchQuery}
                                onChange={(e) => setSearchQuery(e.target.value)}
                                placeholder="Search partner users..."
                                className="pl-10 pr-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white w-64"
                            />
                            {searchQuery && filteredUsers && filteredUsers.length > 0 && (
                                <div className="absolute top-full left-0 right-0 mt-2 bg-white dark:bg-gray-800 border border-gray-100 dark:border-gray-700 rounded-xl shadow-xl z-10 overflow-hidden">
                                    {filteredUsers.map(user => (
                                        <button
                                            key={user.user_name}
                                            onClick={() => {
                                                setSelectedUserName(user.user_name);
                                                setSearchQuery('');
                                            }}
                                            className="w-full text-left px-4 py-3 hover:bg-gray-50 dark:hover:bg-gray-900 flex flex-col border-b border-gray-50 dark:border-gray-800 last:border-0"
                                        >
                                            <span className="font-bold dark:text-white">{user.user_name}</span>
                                            <span className="text-[10px] text-gray-500">{user.email}</span>
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>
                        <button className="px-6 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold rounded-xl shadow-lg shadow-indigo-500/20 transition-all flex items-center gap-2">
                            <Plus size={18} />
                            Invite Partner
                        </button>
                    </div>
                </div>
            </div>

            {!selectedUserName ? (
                <div className="bg-gray-50 dark:bg-gray-950 rounded-2xl p-12 border border-dashed border-gray-300 dark:border-gray-800 text-center">
                    <div className="w-20 h-20 bg-white dark:bg-gray-800 rounded-2xl flex items-center justify-center border border-gray-200 dark:border-gray-700 mb-6 mx-auto shadow-xl">
                        <Users size={40} className="text-gray-300" />
                    </div>
                    <h4 className="text-xl font-bold dark:text-white mb-2">Select a user to audit partner access</h4>
                    <p className="text-sm text-gray-500 max-w-sm mx-auto">
                        Manage external credentials, data sharing permissions, and account expiration for third-party contractors and partner organizations.
                    </p>
                </div>
            ) : partnersLoading ? (
                <div className="flex flex-col items-center justify-center p-24">
                    <Loader2 className="animate-spin text-indigo-500 mb-4" size={48} />
                    <p className="text-sm font-bold text-gray-400 uppercase tracking-widest">Loading Partnerships...</p>
                </div>
            ) : partners && partners.length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
                    {partners.map((partner) => (
                        <div
                            key={partner.partner_id}
                            className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 hover:border-indigo-500/50 transition-all duration-300"
                        >
                            <div className="flex justify-between items-start mb-6">
                                <div className="p-3 bg-indigo-50 dark:bg-indigo-900/20 rounded-2xl text-indigo-600">
                                    <Building size={24} />
                                </div>
                                <span className={`px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-widest ${partner.connection_status === 'ACTIVE'
                                    ? 'bg-emerald-100 text-emerald-700'
                                    : 'bg-amber-100 text-amber-700'
                                    }`}>
                                    {partner.connection_status}
                                </span>
                            </div>
                            <h4 className="text-lg font-bold dark:text-white mb-1">{partner.partner_name}</h4>
                            <p className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-6">
                                {partner.partner_type}
                            </p>

                            <div className="space-y-3 mb-6">
                                <div className="flex items-center gap-3 text-sm text-gray-600 dark:text-gray-400">
                                    <ShieldCheck size={16} className="text-emerald-500" />
                                    <span className="font-medium">Secure Data Share: Enabled</span>
                                </div>
                                <div className="flex items-center gap-3 text-sm text-gray-600 dark:text-gray-400">
                                    <Clock size={16} className="text-amber-500" />
                                    <span className="font-medium">Expires: {partner.expiration_date || 'N/A'}</span>
                                </div>
                            </div>

                            <button className="w-full py-3 bg-gray-50 dark:bg-gray-900 hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-xl text-xs font-bold transition-all flex items-center justify-center gap-2">
                                <ExternalLink size={14} />
                                Manage Access Control
                            </button>
                        </div>
                    ))}
                </div>
            ) : (
                <div className="bg-gray-50 dark:bg-gray-950 rounded-2xl p-12 border border-gray-100 dark:border-gray-800 text-center">
                    <div className="w-16 h-16 bg-white dark:bg-gray-800 rounded-2xl flex items-center justify-center border border-gray-200 dark:border-gray-700 mb-4 mx-auto">
                        <Share2 size={32} className="text-gray-300" />
                    </div>
                    <p className="text-sm font-medium text-gray-500">No active partnerships found for this user.</p>
                    <button className="mt-4 text-xs font-bold text-indigo-600 hover:underline">
                        Establish First Connection
                    </button>
                </div>
            )}
        </div>
    );
};

export default PartnerAccess;
