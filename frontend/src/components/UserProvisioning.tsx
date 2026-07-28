import React, { useState } from 'react';
import { UserPlus, Building, Mail, Plus, CheckCircle, Loader2, AlertCircle, Clock } from 'lucide-react';
import { useCreateUser, useSCIMHealth, useSCIMActivity } from '@/hooks/useUser';
import { useRoles } from '@/hooks/useRBAC';
import { rbacAPI } from '@/lib/api';

const UserProvisioning: React.FC = () => {
    const [loginName, setLoginName] = useState('');
    const [firstName, setFirstName] = useState('');
    const [lastName, setLastName] = useState('');
    const [email, setEmail] = useState('');
    const [userType, setUserType] = useState('STANDARD_USER');
    const [initialRole, setInitialRole] = useState('');

    const createUser = useCreateUser();
    const { data: roles, isLoading: rolesLoading } = useRoles();
    const { data: scimHealth, isLoading: scimLoading } = useSCIMHealth();
    const { data: scimActivity } = useSCIMActivity();

    const handleProvision = async () => {
        if (!loginName || !email) {
            alert('Login name and email are required');
            return;
        }

        try {
            // Provision the user account
            await createUser.mutateAsync({
                user_name: loginName,
                user_type: userType,
                email: email,
                display_name: `${firstName} ${lastName}`.trim(),
            });

            // If an initial role was selected, grant it immediately
            if (initialRole) {
                try {
                    await rbacAPI.grantRole({
                        role_name: initialRole,
                        grantee_type: 'USER',
                        grantee_name: loginName,
                        binding_reason: 'Initial provisioning'
                    });
                } catch (roleError: any) {
                    console.error('User created but role grant failed:', roleError);
                    alert(`User created, but failed to grant role "${initialRole}": ${roleError.message}`);
                }
            }

            alert('User provisioned successfully');
            // Reset form
            setLoginName('');
            setFirstName('');
            setLastName('');
            setEmail('');
            setInitialRole('');
        } catch (error: any) {
            console.error('Failed to provision user:', error);
            alert(`Failed to provision user: ${error.response?.data?.detail || error.message}`);
        }
    };

    return (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                    <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                        <UserPlus size={24} />
                    </div>
                    <h3 className="text-xl font-bold dark:text-white">
                        Provision New User
                    </h3>
                </div>
                <div className="space-y-4">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                            Login Name
                        </label>
                        <input
                            type="text"
                            value={loginName}
                            onChange={(e) => setLoginName(e.target.value)}
                            placeholder="j.doe"
                            className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                        />
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                        <div>
                            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                First Name
                            </label>
                            <input
                                type="text"
                                value={firstName}
                                onChange={(e) => setFirstName(e.target.value)}
                                placeholder="John"
                                className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                                Last Name
                            </label>
                            <input
                                type="text"
                                value={lastName}
                                onChange={(e) => setLastName(e.target.value)}
                                placeholder="Doe"
                                className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                            />
                        </div>
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                            Email Address
                        </label>
                        <div className="relative">
                            <Mail
                                className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
                                size={16}
                            />
                            <input
                                type="email"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                                placeholder="john.doe@company.com"
                                className="w-full pl-10 pr-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                            />
                        </div>
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                            User Type
                        </label>
                        <select
                            value={userType}
                            onChange={(e) => setUserType(e.target.value)}
                            className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                        >
                            <option value="STANDARD_USER">Standard User</option>
                            <option value="SERVICE_PRINCIPAL">Service Principal</option>
                            <option value="ADMIN_USER">Admin User</option>
                            <option value="PARTNER_CONTRACTOR">Partner / Contractor</option>
                            <option value="EMAIL_ONLY_USER">Email Only</option>
                        </select>
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                            Initial Role
                        </label>
                        <select
                            value={initialRole}
                            onChange={(e) => setInitialRole(e.target.value)}
                            className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:ring-2 focus:ring-primary-500/20 dark:text-white"
                        >
                            <option value="">Select a role...</option>
                            {rolesLoading ? (
                                <option disabled>Loading roles...</option>
                            ) : (
                                roles?.map(role => (
                                    <option key={role.role_name} value={role.role_name}>
                                        {role.role_name}
                                    </option>
                                ))
                            )}
                        </select>
                    </div>
                    <button
                        onClick={handleProvision}
                        disabled={createUser.isPending}
                        className="w-full py-3 bg-primary-600 hover:bg-primary-700 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
                    >
                        {createUser.isPending ? (
                            <Loader2 size={18} className="animate-spin" />
                        ) : (
                            <Plus size={18} />
                        )}
                        Provision User
                    </button>
                </div>
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                    <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                        <Building size={24} />
                    </div>
                    <h3 className="text-xl font-bold dark:text-white">
                        SCIM / SSO Health
                    </h3>
                </div>
                <div className="space-y-6">
                    {scimLoading ? (
                        <div className="flex justify-center p-8">
                            <Loader2 size={24} className="animate-spin text-primary-500" />
                        </div>
                    ) : (
                        <>
                            <div className={`p-4 ${scimHealth?.status === 'Healthy'
                                ? 'bg-emerald-50 dark:bg-emerald-900/20 border-emerald-100 dark:border-emerald-800/50'
                                : scimHealth?.status === 'Inactive'
                                    ? 'bg-gray-50 dark:bg-gray-900 border-gray-100 dark:border-gray-800'
                                    : 'bg-red-50 dark:bg-red-900/20 border-red-100 dark:border-red-800/50'
                                } rounded-xl border flex items-center gap-4`}>
                                <div className={`p-2 bg-white dark:bg-gray-800 rounded-full ${scimHealth?.status === 'Healthy'
                                    ? 'text-emerald-600'
                                    : scimHealth?.status === 'Inactive'
                                        ? 'text-gray-400'
                                        : 'text-red-600'
                                    }`}>
                                    {scimHealth?.status === 'Healthy' ? <CheckCircle size={20} /> : <AlertCircle size={20} />}
                                </div>
                                <div>
                                    <p className={`text-sm font-bold ${scimHealth?.status === 'Healthy'
                                        ? 'text-emerald-800 dark:text-emerald-400'
                                        : scimHealth?.status === 'Inactive'
                                            ? 'text-gray-600 dark:text-gray-400'
                                            : 'text-red-800 dark:text-red-400'
                                        }`}>
                                        Okta / Azure AD Sync {scimHealth?.status || 'Active'}
                                    </p>
                                    <p className={`text-[10px] ${scimHealth?.status === 'Healthy'
                                        ? 'text-emerald-700 dark:text-emerald-500'
                                        : scimHealth?.status === 'Inactive'
                                            ? 'text-gray-500'
                                            : 'text-red-700 dark:text-red-500'
                                        } uppercase font-bold tracking-widest`}>
                                        Status: {scimHealth?.status} • {scimHealth?.last_sync ? `Last Sync: ${scimHealth.last_sync}` : 'No sync data'}
                                    </p>
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div className="p-3 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800">
                                    <p className="text-[10px] text-gray-500 uppercase font-bold mb-1">Users Syncing</p>
                                    <p className="text-lg font-black dark:text-white">{scimHealth?.users_syncing?.toLocaleString() || '0'}</p>
                                </div>
                                <div className="p-3 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800">
                                    <p className="text-[10px] text-gray-500 uppercase font-bold mb-1">Group Mappings</p>
                                    <p className="text-lg font-black dark:text-white">{scimHealth?.group_mappings || '0'}</p>
                                </div>
                            </div>
                        </>
                    )}

                    <div className="space-y-4">
                        <h4 className="text-xs font-bold text-gray-400 uppercase tracking-widest px-1">
                            Live Auto-Provisioning Feed
                        </h4>
                        {!scimActivity || scimActivity.length === 0 ? (
                            <div className="text-center py-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-dashed border-gray-200 dark:border-gray-800">
                                <p className="text-xs text-gray-500">No recent activity detected.</p>
                            </div>
                        ) : (
                            scimActivity.map((sync, i) => (
                                <div
                                    key={sync.id || i}
                                    className="flex items-center justify-between text-xs p-3 border-b border-gray-50 dark:border-gray-800 hover:bg-gray-50/50 dark:hover:bg-gray-900/50 transition-colors"
                                >
                                    <div className="flex flex-col">
                                        <span className="font-bold dark:text-gray-200">
                                            {sync.user_name}
                                        </span>
                                        <span className={`text-[10px] font-medium ${sync.status === 'SUCCESS' ? 'text-emerald-600' : 'text-amber-600'}`}>
                                            {sync.event_type} • {sync.source}
                                        </span>
                                    </div>
                                    <div className="text-right flex flex-col items-end">
                                        <div className="flex items-center gap-1 text-gray-400">
                                            <Clock size={10} />
                                            <span>
                                                {new Date(sync.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                            </span>
                                        </div>
                                        <span className={`text-[10px] px-1.5 py-0.5 rounded-full font-bold ${sync.status === 'SUCCESS'
                                            ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-900/20 dark:text-emerald-400'
                                            : 'bg-amber-50 text-amber-700 dark:bg-amber-900/20 dark:text-amber-400'
                                            }`}>
                                            {sync.status}
                                        </span>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default UserProvisioning;
