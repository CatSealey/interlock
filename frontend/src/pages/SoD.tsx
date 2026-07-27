import React, { useState, useEffect, useMemo } from 'react';
import {
  Scale,
  ShieldAlert,
  Search,
  Unlock,
  ClipboardCheck,
  Plus,
  Trash2,
  CheckCircle,
  AlertTriangle,
  Info,
  Shield,
  ArrowRight,
  Filter,
  History
} from 'lucide-react';
import { useSettings } from '../hooks/useSettings';

interface SoDConstraint {
  constraint_name: string;
  constraint_type: string;
  role_or_function_a: string;
  role_or_function_b: string;
  description?: string;
  severity: string;
  is_enabled: boolean;
  enforced_on?: string;
}

interface SoDViolation {
  violation_id: string;
  constraint_name: string;
  user_or_role: string;
  violation_type: string;
  role_a: string;
  role_b: string;
  severity: string;
  is_resolved: boolean;
  resolution_notes?: string;
}

const SoD: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<'matrix' | 'scanner' | 'exceptions' | 'audit'>('matrix');
  const [constraints, setConstraints] = useState<SoDConstraint[]>([]);
  const [violations, setViolations] = useState<SoDViolation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Form states
  const [newConstraint, setNewConstraint] = useState<Partial<SoDConstraint>>({
    constraint_type: 'ROLE_CONFLICT',
    severity: 'HIGH'
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [constraintsRes, violationsRes] = await Promise.all([
        fetch('/api/v1/sod/constraints'),
        fetch('/api/v1/sod/violations')
      ]);

      if (!constraintsRes.ok || !violationsRes.ok) throw new Error('Failed to fetch SoD data');

      const constraintsData = await constraintsRes.json();
      const violationsData = await violationsRes.json();

      setConstraints(constraintsData);
      setViolations(violationsData);
      setError(null);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const tabs = useMemo(() => {
    const allTabs = [
      { id: 'matrix', label: 'Conflict Matrix', icon: <Scale size={18} className="text-primary-600" />, streamlitName: 'Conflict Matrix' },
      { id: 'scanner', label: 'Violation Scanner', icon: <Search size={18} className="text-primary-600" />, streamlitName: 'Violation Scanner' },
      { id: 'exceptions', label: 'Break-Glass Exceptions', icon: <Unlock size={18} className="text-primary-600" />, streamlitName: 'Break-Glass Exceptions' },
      { id: 'audit', label: 'Exception Audit', icon: <ClipboardCheck size={18} className="text-primary-600" />, streamlitName: 'Exception Audit' },
    ];

    if (!settings) return allTabs;

    const pageSettings = settings['3_SoD_Workspace'];
    if (!pageSettings?.tabs) return allTabs;

    return allTabs.filter(tab => {
      return pageSettings.tabs[tab.streamlitName] !== false;
    });
  }, [settings]);

  // Ensure active tab is valid
  useEffect(() => {
    if (tabs.length > 0 && !tabs.find(t => t.id === activeTab)) {
      setActiveTab(tabs[0].id as any);
    }
  }, [tabs, activeTab]);

  const handleCreateConstraint = async () => {
    if (!newConstraint.constraint_name || !newConstraint.role_or_function_a || !newConstraint.role_or_function_b) {
      setError("Please fill in all required fields");
      return;
    }

    try {
      const response = await fetch('/api/v1/sod/constraints', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newConstraint)
      });

      if (!response.ok) throw new Error('Failed to create constraint');

      setNewConstraint({ constraint_type: 'ROLE_CONFLICT', severity: 'HIGH' });
      await fetchData();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleDeleteConstraint = async (name: string) => {
    try {
      const response = await fetch(`/api/v1/sod/constraints/${name}`, {
        method: 'DELETE'
      });
      if (!response.ok) throw new Error('Failed to delete constraint');
      await fetchData();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleResolveViolation = async (violationId: string, notes: string) => {
    try {
      const response = await fetch('/api/v1/sod/violations/resolve', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ violation_id: violationId, notes })
      });
      if (!response.ok) throw new Error('Failed to resolve violation');
      await fetchData();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity.toUpperCase()) {
      case 'CRITICAL': return 'text-red-600 bg-red-100 dark:bg-red-900/30 dark:text-red-400';
      case 'HIGH': return 'text-orange-600 bg-orange-100 dark:bg-orange-900/30 dark:text-orange-400';
      case 'MEDIUM': return 'text-yellow-600 bg-yellow-100 dark:bg-yellow-900/30 dark:text-yellow-400';
      default: return 'text-blue-600 bg-blue-100 dark:bg-blue-900/30 dark:text-blue-400';
    }
  };

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white flex items-center gap-3">
            <Scale className="text-primary-600" size={32} />
            SoD Workspace
          </h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            Segregation of Duties - Conflict Detection & Exception Management
          </p>
        </div>
        <button
          onClick={fetchData}
          className="px-4 py-2 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors shadow-sm"
        >
          Refresh Data
        </button>
      </div>

      {/* Navigation Tabs */}
      <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as any)}
            className={`flex items-center gap-2 px-6 py-4 text-sm whitespace-nowrap border-b-2 transition-all duration-200 ${activeTab === tab.id
              ? 'border-primary-600 text-primary-600'
              : 'border-transparent text-gray-400 hover:text-gray-600 hover:border-gray-300'
              }`}
          >
            {tab.icon}
            {tab.label}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="flex flex-col items-center justify-center py-24 bg-white dark:bg-gray-800 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mb-4"></div>
          <p className="text-gray-500 dark:text-gray-400 font-medium">Analyzing privilege graph...</p>
        </div>
      ) : error ? (
        <div className="p-4 bg-red-50 dark:bg-red-900/20 border border-red-100 dark:border-red-900/30 rounded-xl flex items-center gap-3 text-red-700 dark:text-red-400 shadow-sm animate-in fade-in duration-300">
          <AlertTriangle size={20} />
          <p className="font-medium">{error}</p>
        </div>
      ) : (
        <div className="space-y-8 animate-in fade-in slide-in-from-bottom-2 duration-500">
          {activeTab === 'matrix' && (
            <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
              <div className="xl:col-span-1 space-y-6">
                <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                  <div className="flex items-center gap-2 mb-6 text-primary-600">
                    <Plus size={24} />
                    <h3 className="text-lg font-bold dark:text-white">Define Role Conflict</h3>
                  </div>
                  <div className="space-y-4">
                    <div>
                      <label className="block text-xs font-bold uppercase tracking-wider text-gray-500 mb-2">Constraint Name</label>
                      <input
                        type="text"
                        value={newConstraint.constraint_name || ''}
                        onChange={e => setNewConstraint({ ...newConstraint, constraint_name: e.target.value })}
                        placeholder="e.g., HR_PAYROLL_ISOLATION"
                        className="w-full px-4 py-2.5 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                      />
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-xs font-bold uppercase tracking-wider text-gray-500 mb-2">Role/Func A</label>
                        <input
                          type="text"
                          value={newConstraint.role_or_function_a || ''}
                          onChange={e => setNewConstraint({ ...newConstraint, role_or_function_a: e.target.value })}
                          placeholder="HR_ADMIN"
                          className="w-full px-4 py-2.5 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                        />
                      </div>
                      <div>
                        <label className="block text-xs font-bold uppercase tracking-wider text-gray-500 mb-2">Role/Func B</label>
                        <input
                          type="text"
                          value={newConstraint.role_or_function_b || ''}
                          onChange={e => setNewConstraint({ ...newConstraint, role_or_function_b: e.target.value })}
                          placeholder="PAYROLL_MGR"
                          className="w-full px-4 py-2.5 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                        />
                      </div>
                    </div>
                    <div>
                      <label className="block text-xs font-bold uppercase tracking-wider text-gray-500 mb-2">Severity Level</label>
                      <select
                        value={newConstraint.severity}
                        onChange={e => setNewConstraint({ ...newConstraint, severity: e.target.value })}
                        className="w-full px-4 py-2.5 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 outline-none transition-all dark:text-white"
                      >
                        <option value="CRITICAL">Critical Impact</option>
                        <option value="HIGH">High Risk</option>
                        <option value="MEDIUM">Medium Risk</option>
                        <option value="LOW">Compliance Warning</option>
                      </select>
                    </div>
                    <button
                      onClick={handleCreateConstraint}
                      className="w-full py-3 bg-primary-600 hover:bg-primary-700 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 transition-all flex items-center justify-center gap-2 mt-2"
                    >
                      <CheckCircle size={20} />
                      Add to Database
                    </button>
                  </div>
                </div>
              </div>

              <div className="xl:col-span-2 space-y-6">
                <div className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                  <div className="flex items-center justify-between mb-6">
                    <div className="flex items-center gap-2">
                      <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                        <Scale size={24} />
                      </div>
                      <h3 className="text-lg font-bold dark:text-white">Active SoD Constraints</h3>
                    </div>
                    <span className="text-xs font-bold text-gray-400 uppercase bg-gray-100 dark:bg-gray-900 px-3 py-1 rounded-full border border-gray-200 dark:border-gray-700">
                      {constraints.length} Constraints Active
                    </span>
                  </div>

                  {constraints.length === 0 ? (
                    <div className="flex flex-col items-center justify-center py-20 text-gray-400 bg-gray-50/50 dark:bg-gray-900/30 rounded-2xl border-2 border-dashed border-gray-100 dark:border-gray-800">
                      <Scale size={64} className="mb-4 opacity-10" />
                      <p className="font-bold">Conflict Matrix is Empty</p>
                      <p className="text-sm mt-1">Start by defining conflicting permissions.</p>
                    </div>
                  ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {constraints.map((constraint, idx) => (
                        <div key={idx} className="group p-5 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-2xl hover:border-primary-500/50 transition-all shadow-sm hover:shadow-md">
                          <div className="flex justify-between items-start mb-4">
                            <h4 className="font-bold dark:text-white truncate pr-2">{constraint.constraint_name}</h4>
                            <button
                              onClick={() => handleDeleteConstraint(constraint.constraint_name)}
                              className="p-1.5 text-gray-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg transition-colors"
                            >
                              <Trash2 size={16} className="text-primary-600" />
                            </button>
                          </div>
                          <div className="flex items-center gap-3 mb-4">
                            <div className="flex-1 px-3 py-2 bg-gray-50 dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700 text-sm font-mono text-primary-600 dark:text-primary-400 text-center truncate">
                              {constraint.role_or_function_a}
                            </div>
                            <ArrowRight size={16} className="text-gray-300" />
                            <div className="flex-1 px-3 py-2 bg-gray-50 dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700 text-sm font-mono text-primary-600 dark:text-primary-400 text-center truncate">
                              {constraint.role_or_function_b}
                            </div>
                          </div>
                          <div className="flex items-center justify-between mt-2">
                            <span className={`px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider ${getSeverityColor(constraint.severity)}`}>
                              {constraint.severity}
                            </span>
                            <span className="text-[10px] items-center gap-1.5 text-gray-400 flex font-bold uppercase">
                              <Info size={12} />
                              System Restricted
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {activeTab === 'scanner' && (
            <div className="space-y-6">
              <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center justify-between mb-8">
                  <div className="flex items-center gap-3">
                    <div className="p-2.5 bg-orange-50 dark:bg-orange-900/30 rounded-xl text-orange-600">
                      <ShieldAlert size={28} />
                    </div>
                    <div>
                      <h3 className="text-xl font-bold dark:text-white">Live Violation Scanner</h3>
                      <p className="text-sm text-gray-500 dark:text-gray-400">Detecting toxic privilege combinations across the RBAC graph</p>
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <div className="flex items-center gap-2 px-3 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl">
                      <Filter size={14} className="text-gray-400" />
                      <select className="bg-transparent text-sm font-bold outline-none dark:text-white">
                        <option>All severities</option>
                        <option>Unresolved Only</option>
                      </select>
                    </div>
                  </div>
                </div>

                {violations.filter(v => !v.is_resolved).length === 0 ? (
                  <div className="flex flex-col items-center justify-center py-20 bg-green-50/50 dark:bg-green-900/10 rounded-2xl border-2 border-dashed border-green-100 dark:border-green-900/20">
                    <CheckCircle size={64} className="text-green-500 mb-4 opacity-20" />
                    <p className="font-bold text-green-700 dark:text-green-400 text-lg">Clean Slate: No Violations</p>
                    <p className="text-green-600/60 dark:text-green-400/60 text-sm mt-1">All users and roles comply with defined SoD constraints.</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {violations.filter(v => !v.is_resolved).map((violation, idx) => (
                      <div key={idx} className="p-6 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-2xl shadow-xs hover:shadow-md transition-all">
                        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
                          <div className="flex items-start gap-4">
                            <div className="mt-1 p-2 bg-red-50 dark:bg-red-900/30 rounded-lg text-red-600">
                              <AlertTriangle size={20} />
                            </div>
                            <div>
                              <div className="flex items-center gap-2 mb-1">
                                <h4 className="font-bold text-lg dark:text-white">{violation.user_or_role}</h4>
                                <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider ${getSeverityColor(violation.severity)}`}>
                                  {violation.severity}
                                </span>
                              </div>
                              <p className="text-sm text-gray-500 mb-3">Violation of <span className="font-bold text-gray-700 dark:text-gray-300">{violation.constraint_name}</span> detected</p>
                              <div className="flex items-center gap-3">
                                <code className="px-2 py-1 bg-gray-100 dark:bg-gray-800 text-xs rounded border border-gray-200 dark:border-gray-700 text-red-600 dark:text-red-400">{violation.role_a}</code>
                                <span className="text-gray-300 font-bold">+</span>
                                <code className="px-2 py-1 bg-gray-100 dark:bg-gray-800 text-xs rounded border border-gray-200 dark:border-gray-700 text-red-600 dark:text-red-400">{violation.role_b}</code>
                              </div>
                            </div>
                          </div>
                          <div className="flex gap-2">
                            <button className="flex-1 md:flex-none px-4 py-2 text-sm font-bold text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-xl transition-colors">
                              Details
                            </button>
                            <button
                              onClick={() => handleResolveViolation(violation.violation_id, "Mitigated via technical controls")}
                              className="flex-1 md:flex-none px-4 py-2 text-sm font-bold bg-gray-900 dark:bg-primary-600 text-white hover:bg-black dark:hover:bg-primary-700 rounded-xl transition-colors shadow-lg shadow-primary-500/10"
                            >
                              Grant Exception
                            </button>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}

          {activeTab === 'audit' && (
            <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 overflow-hidden">
              <div className="p-6 border-b border-gray-100 dark:border-gray-700 flex items-center justify-between bg-gray-50/50 dark:bg-gray-900/50">
                <div className="flex items-center gap-2">
                  <History size={20} className="text-primary-600" />
                  <h3 className="font-bold dark:text-white">Historical Exception Logs</h3>
                </div>
                <div className="text-xs font-bold text-primary-600 dark:text-primary-400 bg-primary-50 dark:bg-primary-900/30 px-3 py-1 rounded-full uppercase">
                  Audited System
                </div>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left">
                  <thead>
                    <tr className="text-[11px] font-bold text-gray-400 tracking-widest uppercase border-b border-gray-100 dark:border-gray-700">
                      <th className="px-6 py-4">Subject</th>
                      <th className="px-6 py-4">Constraint</th>
                      <th className="px-6 py-4">Role A</th>
                      <th className="px-6 py-4">Role B</th>
                      <th className="px-6 py-4">Status</th>
                      <th className="px-6 py-4">Notes</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50 dark:divide-gray-800">
                    {violations.filter(v => v.is_resolved).map((violation, idx) => (
                      <tr key={idx} className="hover:bg-gray-50 dark:hover:bg-gray-900/40 transition-colors">
                        <td className="px-6 py-4">
                          <span className="font-bold text-gray-900 dark:text-white">{violation.user_or_role}</span>
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-500">{violation.constraint_name}</td>
                        <td className="px-6 py-4"><code className="text-xs bg-gray-100 dark:bg-gray-800 px-1.5 py-0.5 rounded">{violation.role_a}</code></td>
                        <td className="px-6 py-4"><code className="text-xs bg-gray-100 dark:bg-gray-800 px-1.5 py-0.5 rounded">{violation.role_b}</code></td>
                        <td className="px-6 py-4">
                          <span className="inline-flex items-center gap-1 text-[10px] font-bold text-green-600 bg-green-100 dark:bg-green-900/30 dark:text-green-400 px-2 py-0.5 rounded-full uppercase">
                            <CheckCircle size={10} /> Resolved
                          </span>
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-400 italic">
                          {violation.resolution_notes || 'No notes provided'}
                        </td>
                      </tr>
                    ))}
                    {violations.filter(v => v.is_resolved).length === 0 && (
                      <tr>
                        <td colSpan={6} className="px-6 py-12 text-center text-gray-400 italic font-medium">
                          No historical exceptions found in the vault.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {activeTab === 'exceptions' && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Unlock size={24} className="text-primary-600" />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">Active Break-Glass Sessions</h3>
                </div>
                <div className="space-y-4">
                  <div className="p-4 bg-amber-50 dark:bg-amber-900/20 rounded-xl border border-amber-100 dark:border-amber-800/50">
                    <div className="flex justify-between items-start mb-2">
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-amber-700 dark:text-amber-400">J_DOE</span>
                        <span className="text-[10px] bg-amber-200 dark:bg-amber-800 text-amber-800 dark:text-amber-200 px-1.5 py-0.5 rounded font-bold uppercase">ACCOUNTADMIN</span>
                      </div>
                      <span className="text-[10px] font-mono text-amber-600">Expires in 14m</span>
                    </div>
                    <p className="text-xs text-amber-800/70 dark:text-amber-400/70 italic">"Emergency patching of production pipeline - Incident #4421"</p>
                  </div>
                  <button className="w-full py-4 border-2 border-dashed border-gray-100 dark:border-gray-700 hover:border-primary-500 hover:bg-primary-50/30 dark:hover:bg-primary-900/10 text-gray-400 hover:text-primary-600 rounded-2xl transition-all flex flex-col items-center justify-center gap-2">
                    <Plus size={24} />
                    <span className="font-bold">Request New Exception</span>
                    <span className="text-[10px] opacity-60">Justification & Multi-Factor Approval Required</span>
                  </button>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <div className="flex items-center gap-3 mb-6">
                  <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg">
                    <Shield size={24} className="text-primary-600" />
                  </div>
                  <h3 className="text-xl font-bold dark:text-white">Recent Approvals</h3>
                </div>
                <div className="space-y-3">
                  {[
                    { user: 'S_SMITH', role: 'SECURITYADMIN', time: '2 hours ago', status: 'Expired' },
                    { user: 'B_BROWN', role: 'ACCOUNTADMIN', time: 'Yesterday', status: 'Revoked' },
                  ].map((ex, i) => (
                    <div key={i} className="flex items-center justify-between p-3 bg-gray-50/50 dark:bg-gray-900/50 rounded-xl border border-gray-100 dark:border-gray-800">
                      <div>
                        <p className="text-sm font-bold dark:text-white">{ex.user}</p>
                        <p className="text-[10px] text-gray-400">{ex.role} • {ex.time}</p>
                      </div>
                      <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">{ex.status}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default SoD;
