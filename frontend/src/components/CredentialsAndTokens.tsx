import React, { useState } from 'react';
import { Ticket, RefreshCcw, Lock, Plus, Key, Loader2, ShieldAlert } from 'lucide-react';
import { useUsers, useUserCredentials, useRotateCredential } from '@/hooks/useUser';

const CredentialsAndTokens: React.FC = () => {
    const [selectedUser, setSelectedUser] = useState('');
    const { data: users } = useUsers();
    const { data: credentials, isLoading: credentialsLoading } = useUserCredentials(selectedUser);
    const rotateCredential = useRotateCredential();

    const handleRotate = async (credentialId: string) => {
        if (!selectedUser) return;
        try {
            await rotateCredential.mutateAsync({ user_name: selectedUser, credential_id: credentialId });
            alert('Rotation initiated successfully');
        } catch (error) {
            alert('Failed to rotate credential');
        }
    };

    return (
        <div className="space-y-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
                    <div className="flex items-center gap-3">
                        <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                            <Key size={24} />
                        </div>
                        <div>
                            <h3 className="text-xl font-bold dark:text-white">Credentials & Access Governance</h3>
                            <p className="text-sm text-gray-500">Manage PATs, RSA keys, and SCIM bearer tokens</p>
                        </div>
                    </div>
                    <select
                        value={selectedUser}
                        onChange={(e) => setSelectedUser(e.target.value)}
                        className="px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white min-w-[250px]"
                    >
                        <option value="">Select a user for credential audit...</option>
                        {users?.map(user => (
                            <option key={user.user_name} value={user.user_name}>{user.email || user.user_name}</option>
                        ))}
                    </select>
                </div>
            </div>

            {!selectedUser ? (
                <div className="bg-gray-50 dark:bg-gray-950 rounded-2xl p-12 border border-dashed border-gray-300 dark:border-gray-800 text-center">
                    <Ticket className="mx-auto text-gray-300 mb-4" size={48} />
                    <h4 className="font-bold dark:text-white mb-2">Select a user to manage credentials</h4>
                    <p className="text-sm text-gray-500 max-w-xs mx-auto">Analyze existing tokens, rotate RSA keys, or issue new service principal access.</p>
                </div>
            ) : (
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
                    <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                        <div className="flex items-center justify-between mb-6">
                            <div className="flex items-center gap-3">
                                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                                    <Ticket size={20} />
                                </div>
                                <h3 className="text-lg font-bold dark:text-white">API Keys & PAT Tokens</h3>
                            </div>
                            <button className="p-2 hover:bg-gray-50 dark:hover:bg-gray-700 rounded-lg transition-all text-primary-600">
                                <Plus size={20} />
                            </button>
                        </div>

                        {credentialsLoading ? (
                            <div className="flex justify-center p-8">
                                <Loader2 className="animate-spin text-primary-500" />
                            </div>
                        ) : credentials && credentials.length > 0 ? (
                            <div className="space-y-4">
                                {credentials.map((cred) => (
                                    <div key={cred.credential_id} className="p-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-700">
                                        <div className="flex justify-between items-center mb-2">
                                            <span className="text-sm font-bold dark:text-white uppercase tracking-tight">{cred.credential_id}</span>
                                            <span className={`text-[9px] px-2 py-0.5 rounded-full font-bold ${cred.status === 'ACTIVE' ? 'bg-emerald-100 text-emerald-700' : 'bg-rose-100 text-rose-700'
                                                }`}>
                                                {cred.status}
                                            </span>
                                        </div>
                                        <div className="flex items-center justify-between">
                                            <p className="text-[10px] text-gray-500 font-mono">Fingerprint: {cred.fingerprint || 'N/A'}</p>
                                            <p className="text-[10px] text-gray-400">Expires: {cred.expires_at || 'Never'}</p>
                                        </div>
                                        <div className="flex gap-2 mt-4">
                                            <button className="flex-1 py-1.5 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg text-[10px] font-bold dark:text-white hover:bg-gray-50 transition-all">
                                                Revoke
                                            </button>
                                            <button
                                                onClick={() => handleRotate(cred.credential_id)}
                                                disabled={rotateCredential.isPending}
                                                className="flex-1 py-1.5 bg-primary-600 text-white rounded-lg text-[10px] font-bold hover:bg-primary-700 transition-all disabled:opacity-50"
                                            >
                                                {rotateCredential.isPending ? <Loader2 size={12} className="animate-spin mx-auto" /> : 'Rotate'}
                                            </button>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <div className="text-center p-8 border-2 border-dashed border-gray-100 dark:border-gray-800 rounded-2xl">
                                <p className="text-xs text-gray-500">No active tokens found for this user.</p>
                                <button className="mt-4 text-xs font-bold text-primary-600 hover:underline">Issue First Token</button>
                            </div>
                        )}
                    </div>

                    <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                        <div className="flex items-center gap-3 mb-6">
                            <div className="p-2 bg-amber-50 dark:bg-amber-900/30 rounded-lg text-amber-600">
                                <RefreshCcw size={20} />
                            </div>
                            <h3 className="text-lg font-bold dark:text-white">Service Principal Key Rotation</h3>
                        </div>
                        <div className="space-y-6">
                            <div className="flex items-start gap-4 p-4 bg-amber-50 dark:bg-amber-900/10 rounded-xl border border-amber-100 dark:border-amber-900/50">
                                <ShieldAlert className="text-amber-600 mt-1" size={20} />
                                <div>
                                    <p className="text-sm font-bold text-amber-800 dark:text-amber-400">Rotation Required</p>
                                    <p className="text-xs text-amber-700 dark:text-amber-500">
                                        Last rotation was 184 days ago. Industry standard is 90 days.
                                    </p>
                                </div>
                            </div>

                            <div className="space-y-4">
                                <div className="p-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800">
                                    <div className="flex justify-between items-center mb-1">
                                        <span className="text-xs font-bold dark:text-white">RSA_PUBLIC_KEY_1 (Current)</span>
                                        <span className="text-[9px] bg-emerald-100 text-emerald-700 px-2 py-0.5 rounded font-black">ACTIVE</span>
                                    </div>
                                    <p className="text-[10px] font-mono text-gray-400 truncate">MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAv...</p>
                                </div>
                                <div className="p-4 bg-white dark:bg-gray-800 border-2 border-dashed border-gray-200 dark:border-gray-700 rounded-xl">
                                    <div className="flex justify-between items-center mb-1">
                                        <span className="text-xs font-bold text-gray-400">RSA_PUBLIC_KEY_2 (Next)</span>
                                        <span className="text-[9px] text-gray-400 font-black">VACANT</span>
                                    </div>
                                    <button className="text-[10px] font-black text-primary-600 hover:text-primary-700 uppercase tracking-widest mt-2 flex items-center gap-1">
                                        <Plus size={12} /> Stage New Public Key
                                    </button>
                                </div>
                            </div>

                            <div className="pt-4">
                                <h4 className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-4">SCIM Bearer Token Governance</h4>
                                <div className="flex items-center justify-between p-3 bg-indigo-50 dark:bg-indigo-900/10 rounded-xl border border-indigo-100 dark:border-indigo-900/50">
                                    <div className="flex items-center gap-3">
                                        <Lock size={16} className="text-indigo-600" />
                                        <span className="text-xs font-bold text-indigo-900 dark:text-indigo-400">Enterprise Sync Token</span>
                                    </div>
                                    <button className="text-[10px] font-bold text-indigo-700 underline">Generate Token</button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default CredentialsAndTokens;
