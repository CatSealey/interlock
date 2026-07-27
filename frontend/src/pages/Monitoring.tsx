import React, { useState, useMemo, useEffect } from 'react';
import { PieChart, RefreshCcw, Settings, Bell, Download, HeartPulse, User, Lock, Mail, BarChart3 } from 'lucide-react';
import { useSettings } from '../hooks/useSettings';

const Monitoring: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>('drift');

  const tabs = useMemo(() => {
    const allTabs = [
      { id: 'drift', label: 'RBAC Drift', icon: <RefreshCcw size={18} className="text-primary-600" />, streamlitName: 'RBAC Drift' },
      { id: 'tasks', label: 'Task Monitoring', icon: <Settings size={18} className="text-primary-600" />, streamlitName: 'Task Monitoring' },
      { id: 'alerts', label: 'Alert Monitoring', icon: <Bell size={18} className="text-primary-600" />, streamlitName: 'Alert Monitoring' },
      { id: 'ingestion', label: 'Data Ingestion', icon: <Download size={18} className="text-primary-600" />, streamlitName: 'Data Ingestion' },
      { id: 'trust', label: 'Trust Center', icon: <HeartPulse size={18} className="text-primary-600" />, streamlitName: 'Trust Center' },
      { id: 'access', label: 'Access History', icon: <User size={18} className="text-primary-600" />, streamlitName: 'Access History' },
      { id: 'login', label: 'Login History', icon: <Lock size={18} className="text-primary-600" />, streamlitName: 'Login History' },
      { id: 'notifications', label: 'Notifications', icon: <Mail size={18} className="text-primary-600" />, streamlitName: 'Notifications' },
      { id: 'config', label: 'Configuration', icon: <Settings size={18} className="text-primary-600" />, streamlitName: 'Configuration' },
      { id: 'dashboard', label: 'Dashboard', icon: <BarChart3 size={18} className="text-primary-600" />, streamlitName: 'Dashboard' },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings['7_Monitoring'];
    if (!pageSettings?.tabs) return allTabs;

    return allTabs.filter(tab => pageSettings.tabs[tab.streamlitName] !== false);
  }, [settings]);

  useEffect(() => {
    if (tabs.length > 0 && !tabs.find(t => t.id === activeTab)) {
      setActiveTab(tabs[0].id);
    }
  }, [tabs, activeTab]);

  return (
    <div className="max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2 flex items-center gap-3">
          <PieChart className="text-primary-600" size={32} />
          Monitoring & Observability
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Real-time drift detection, task monitoring, and governance alerting dashboard.
        </p>
      </div>

      <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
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

      <div className="space-y-8">
        {activeTab === 'dashboard' && (
          <div className="space-y-8">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              {[
                { label: 'RBAC Drift', value: '2 issues', trend: '-1 ↓', color: 'text-amber-600' },
                { label: 'Active Alerts', value: '5', trend: '+1 ↑', color: 'text-rose-600' },
                { label: 'Health Score', value: '94%', trend: '+2% ↑', color: 'text-emerald-600' },
                { label: 'Compliance', value: '96%', trend: '=', color: 'text-blue-600' },
              ].map((stat, i) => (
                <div key={i} className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                  <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">{stat.label}</p>
                  <p className={`text-2xl font-black ${stat.color}`}>{stat.value}</p>
                  <p className="text-[10px] text-gray-500 mt-2">Trend: {stat.trend}</p>
                </div>
              ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <h3 className="text-lg font-bold dark:text-white mb-6">Recent Security Alerts</h3>
                <div className="space-y-4">
                  {[
                    { alert: 'Drift Detected', severity: 'High', time: '2 min ago', status: 'New' },
                    { alert: 'Policy Violation', severity: 'Medium', time: '15 min ago', status: 'Investigating' },
                    { alert: 'Privilege Escalation', severity: 'High', time: '1 hour ago', status: 'Resolved' },
                  ].map((alert, i) => (
                    <div key={i} className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800">
                      <div className="flex items-center gap-3">
                        <div className={`w-2 h-2 rounded-full ${alert.severity === 'High' ? 'bg-rose-500' : 'bg-amber-500'}`} />
                        <div>
                          <p className="text-sm font-bold dark:text-white">{alert.alert}</p>
                          <p className="text-[10px] text-gray-500">{alert.time}</p>
                        </div>
                      </div>
                      <span className={`text-[10px] font-black uppercase ${alert.status === 'Resolved' ? 'text-emerald-600' : 'text-primary-600'}`}>{alert.status}</span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
                <h3 className="text-lg font-bold dark:text-white mb-6">Task Execution Status</h3>
                <div className="space-y-6">
                  {[
                    { label: 'RBAC Sync', progress: 100, status: 'Success' },
                    { label: 'Audit Log Ingestion', progress: 45, status: 'Running' },
                    { label: 'Compliance Scan', progress: 0, status: 'Scheduled' },
                  ].map((task, i) => (
                    <div key={i} className="space-y-2">
                      <div className="flex justify-between text-xs font-bold uppercase tracking-tighter">
                        <span className="text-gray-400">{task.label}</span>
                        <span className="dark:text-white">{task.status}</span>
                      </div>
                      <div className="h-2 bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                        <div className={`h-full ${task.status === 'Success' ? 'bg-emerald-500' : 'bg-primary-500'} transition-all duration-1000`} style={{ width: `${task.progress}%` }} />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'drift' && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="flex items-center justify-between mb-8">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <RefreshCcw size={24} />
                </div>
                <div>
                  <h3 className="text-xl font-bold dark:text-white">RBAC Drift Detection</h3>
                  <p className="text-sm text-gray-500">Monitor unauthorized role assignments outside the control layer</p>
                </div>
              </div>
              <button className="px-6 py-2 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all flex items-center gap-2">
                <RefreshCcw size={18} />
                Run Detection Scan
              </button>
            </div>

            <div className="p-12 text-center bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-dashed border-gray-200 dark:border-gray-800">
              <RefreshCcw size={48} className="mx-auto text-gray-300 mb-4 animate-spin-slow" />
              <p className="text-gray-500 font-medium">Click the button above to start a live drift detection scan.</p>
            </div>
          </div>
        )}

        {['tasks', 'alerts', 'ingestion', 'trust', 'access', 'login', 'notifications', 'config'].includes(activeTab) && (
          <div className="card p-12 text-center">
            <div className="inline-flex items-center justify-center p-4 bg-orange-50 dark:bg-orange-900/20 rounded-full mb-4">
              {tabs.find(t => t.id === activeTab)?.icon}
            </div>
            <h2 className="text-xl font-bold mb-2">
              {tabs.find(t => t.id === activeTab)?.label}
            </h2>
            <p className="text-slate-600 dark:text-slate-400 max-w-md mx-auto">
              The {tabs.find(t => t.id === activeTab)?.label} monitoring stream is being established with Snowflake account usage schemas.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Monitoring;

