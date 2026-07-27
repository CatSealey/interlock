import React, { useState, useEffect } from 'react';
import { Network, Shield, CheckCircle, Clock, Plus, Trash2, ShieldCheck, Globe, Lock } from 'lucide-react';

interface NetworkPolicy {
    policy_id: string;
    policy_name: string;
    policy_type: string;
    description?: string;
    is_enabled: boolean;
    ip_whitelist_entries: string[];
    vpc_rules: string[];
}

interface AuthPolicy {
    policy_id: string;
    policy_name: string;
    description?: string;
    requires_mfa: boolean;
    requires_sso: boolean;
    ip_restricted: boolean;
    allowed_auth_methods: string[];
    is_enabled: boolean;
}

const AuthNetwork: React.FC = () => {
    const [activeTab, setActiveTab] = useState<'network' | 'auth' | 'compliance' | 'audit'>('network');
    const [networkPolicies, setNetworkPolicies] = useState<NetworkPolicy[]>([]);
    const [authPolicies, setAuthPolicies] = useState<AuthPolicy[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        setLoading(true);
        try {
            const [netRes, authRes] = await Promise.all([
                fetch('http://localhost:8000/api/v1/auth_network/network-policies'),
                fetch('http://localhost:8000/api/v1/auth_network/auth-policies')
            ]);

            if (!netRes.ok || !authRes.ok) throw new Error('Failed to fetch policies');

            const netData = await netRes.json();
            const authData = await authRes.json();

            setNetworkPolicies(netData);
            setAuthPolicies(authData);
            setError(null);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'An error occurred');
        } finally {
            setLoading(false);
        }
    };

    const renderTabs = () => (
        <div className="flex space-x-4 mb-6 border-b border-gray-200 dark:border-gray-700">
            <button
                className={`pb-2 px-4 text-sm font-medium transition-colors ${activeTab === 'network'
                    ? 'border-b-2 border-blue-500 text-blue-600'
                    : 'text-gray-500 hover:text-gray-700'
                    }`}
                onClick={() => setActiveTab('network')}
            >
                <div className="flex items-center gap-2">
                    <Globe size={16} />
                    <span>Network Policies</span>
                </div>
            </button>
            <button
                className={`pb-2 px-4 text-sm font-medium transition-colors ${activeTab === 'auth'
                    ? 'border-b-2 border-blue-500 text-blue-600'
                    : 'text-gray-500 hover:text-gray-700'
                    }`}
                onClick={() => setActiveTab('auth')}
            >
                <div className="flex items-center gap-2">
                    <Lock size={16} />
                    <span>Authentication</span>
                </div>
            </button>
            <button
                className={`pb-2 px-4 text-sm font-medium transition-colors ${activeTab === 'compliance'
                    ? 'border-b-2 border-blue-500 text-blue-600'
                    : 'text-gray-500 hover:text-gray-700'
                    }`}
                onClick={() => setActiveTab('compliance')}
            >
                <div className="flex items-center gap-2">
                    <ShieldCheck size={16} />
                    <span>Compliance</span>
                </div>
            </button>
        </div>
    );

    const renderNetworkTab = () => (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <div>
                    <h2 className="text-xl font-semibold">Network Security Policies</h2>
                    <p className="text-sm text-gray-500">Configure IP whitelisting and VPC rules for Snowflake access.</p>
                </div>
                <button className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors">
                    <Plus size={18} />
                    <span>Create Policy</span>
                </button>
            </div>

            {loading ? (
                <div className="flex justify-center p-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                </div>
            ) : error ? (
                <div className="bg-red-50 text-red-700 p-4 rounded-lg border border-red-200">
                    {error}
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {networkPolicies.map((policy) => (
                        <div key={policy.policy_id} className="bg-white dark:bg-gray-800 border dark:border-gray-700 rounded-xl p-5 shadow-sm hover:shadow-md transition-shadow">
                            <div className="flex justify-between items-start mb-4">
                                <div className="bg-blue-50 dark:bg-blue-900/20 p-2 rounded-lg">
                                    <Network className="text-blue-600 dark:text-blue-400" size={20} />
                                </div>
                                <span className={`px-2 py-1 text-xs rounded-full ${policy.is_enabled ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700'}`}>
                                    {policy.is_enabled ? 'Enabled' : 'Disabled'}
                                </span>
                            </div>
                            <h3 className="font-semibold text-lg mb-1">{policy.policy_name}</h3>
                            <p className="text-sm text-gray-500 mb-4 h-10 overflow-hidden">{policy.description || 'No description provided.'}</p>

                            <div className="space-y-2 mb-6">
                                <div className="flex justify-between text-xs">
                                    <span className="text-gray-500">IP Whitelist:</span>
                                    <span className="font-medium">{policy.ip_whitelist_entries?.length || 0} entries</span>
                                </div>
                                <div className="flex justify-between text-xs">
                                    <span className="text-gray-500">VPC Rules:</span>
                                    <span className="font-medium">{policy.vpc_rules?.length || 0} rules</span>
                                </div>
                            </div>

                            <div className="flex gap-2">
                                <button className="flex-1 text-sm bg-gray-50 dark:bg-gray-700 hover:bg-gray-100 py-2 rounded-lg transition-colors">Edit</button>
                                <button className="p-2 text-red-500 hover:bg-red-50 rounded-lg transition-colors">
                                    <Trash2 size={18} />
                                </button>
                            </div>
                        </div>
                    ))}
                    {networkPolicies.length === 0 && (
                        <div className="col-span-full text-center p-12 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
                            <p className="text-gray-500">No network policies found. Create one to get started.</p>
                        </div>
                    )}
                </div>
            )}
        </div>
    );

    const renderAuthTab = () => (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <div>
                    <h2 className="text-xl font-semibold">Authentication Policies</h2>
                    <p className="text-sm text-gray-500">Manage MFA, SSO, and authentication methods across your account.</p>
                </div>
                <button className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors">
                    <Plus size={18} />
                    <span>Create Policy</span>
                </button>
            </div>

            {loading ? (
                <div className="flex justify-center p-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                </div>
            ) : error ? (
                <div className="bg-red-50 text-red-700 p-4 rounded-lg border border-red-200">
                    {error}
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {authPolicies.map((policy) => (
                        <div key={policy.policy_id} className="bg-white dark:bg-gray-800 border dark:border-gray-700 rounded-xl p-5 shadow-sm hover:shadow-md transition-shadow">
                            <div className="flex justify-between items-start mb-4">
                                <div className="bg-purple-50 dark:bg-purple-900/20 p-2 rounded-lg">
                                    <Shield className="text-purple-600 dark:text-purple-400" size={20} />
                                </div>
                                <span className={`px-2 py-1 text-xs rounded-full ${policy.is_enabled ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700'}`}>
                                    {policy.is_enabled ? 'Enabled' : 'Disabled'}
                                </span>
                            </div>
                            <h3 className="font-semibold text-lg mb-1">{policy.policy_name}</h3>
                            <p className="text-sm text-gray-500 mb-4 h-10 overflow-hidden">{policy.description || 'No description provided.'}</p>

                            <div className="space-y-3 mb-6">
                                <div className="flex items-center gap-2 text-xs">
                                    {policy.requires_mfa ? <CheckCircle size={14} className="text-green-500" /> : <Clock size={14} className="text-gray-300" />}
                                    <span className={policy.requires_mfa ? "text-gray-900 dark:text-gray-200" : "text-gray-400"}>MFA Required</span>
                                </div>
                                <div className="flex items-center gap-2 text-xs">
                                    {policy.requires_sso ? <CheckCircle size={14} className="text-green-500" /> : <Clock size={14} className="text-gray-300" />}
                                    <span className={policy.requires_sso ? "text-gray-900 dark:text-gray-200" : "text-gray-400"}>SSO Enforced</span>
                                </div>
                                <div className="flex items-center gap-2 text-xs">
                                    {policy.ip_restricted ? <CheckCircle size={14} className="text-green-500" /> : <Clock size={14} className="text-gray-300" />}
                                    <span className={policy.ip_restricted ? "text-gray-900 dark:text-gray-200" : "text-gray-400"}>IP Restricted</span>
                                </div>
                            </div>

                            <div className="flex gap-2">
                                <button className="flex-1 text-sm bg-gray-50 dark:bg-gray-700 hover:bg-gray-100 py-2 rounded-lg transition-colors">Edit</button>
                                <button className="p-2 text-red-500 hover:bg-red-50 rounded-lg transition-colors">
                                    <Trash2 size={18} />
                                </button>
                            </div>
                        </div>
                    ))}
                    {authPolicies.length === 0 && (
                        <div className="col-span-full text-center p-12 bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
                            <p className="text-gray-500">No authentication policies found. Create one to get started.</p>
                        </div>
                    )}
                </div>
            )}
        </div>
    );

    return (
        <div className="max-w-7xl mx-auto p-8">
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">Auth & Network Security</h1>
                <p className="text-gray-500 dark:text-gray-400">Manage access controls and authentication protocols for your Snowflake landscape.</p>
            </div>

            {renderTabs()}

            <div className="mt-6">
                {activeTab === 'network' && renderNetworkTab()}
                {activeTab === 'auth' && renderAuthTab()}
                {activeTab === 'compliance' && (
                    <div className="p-12 text-center bg-gray-50 dark:bg-gray-900/50 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
                        <ShieldCheck size={48} className="mx-auto mb-4 text-gray-300" />
                        <h3 className="text-lg font-medium">Compliance Dashboard</h3>
                        <p className="text-gray-500 max-w-md mx-auto">This module will provide real-time compliance tracking against frameworks like SOC2, HIPAA, and custom security standards.</p>
                    </div>
                )}
            </div>
        </div>
    );
};

export default AuthNetwork;

