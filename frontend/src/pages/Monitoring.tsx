import React, { useState, useMemo, useEffect } from 'react';
import { PieChart, RefreshCcw, Settings, Bell, Download, HeartPulse, User, Lock, Mail, BarChart3 } from 'lucide-react';
import { useSettings } from '../hooks/useSettings';

const Monitoring: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>('drift');

  const tabs = useMemo(() => {
    const allTabs = [
      { id: 'drift', label: 'RBAC Drift', icon: <RefreshCcw size={18} className="text-primary-600" />, streamlitName: '🔄 RBAC Drift' },
      { id: 'tasks', label: 'Task Monitoring', icon: <Settings size={18} className="text-primary-600" />, streamlitName: '⚙️ Task Monitoring' },
      { id: 'alerts', label: 'Alert Monitoring', icon: <Bell size={18} className="text-primary-600" />, streamlitName: '🔔 Alert Monitoring' },
      { id: 'ingestion', label: 'Data Ingestion', icon: <Download size={18} className="text-primary-600" />, streamlitName: '📥 Data Ingestion' },
      { id: 'trust', label: 'Trust Center', icon: <HeartPulse size={18} className="text-primary-600" />, streamlitName: '🏥 Trust Center' },
      { id: 'access', label: 'Access History', icon: <User size={18} className="text-primary-600" />, streamlitName: '👤 Access History' },
      { id: 'login', label: 'Login History', icon: <Lock size={18} className="text-primary-600" />, streamlitName: '🔐 Login History' },
      { id: 'notifications', label: 'Notifications', icon: <Mail size={18} className="text-primary-600" />, streamlitName: '📮 Notifications' },
      { id: 'config', label: 'Configuration', icon: <Settings size={18} className="text-primary-600" />, streamlitName: '⚙️ Configuration' },
      { id: 'dashboard', label: 'Dashboard', icon: <BarChart3 size={18} className="text-primary-600" />, streamlitName: '📈 Dashboard' },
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

      <div className="card p-12 text-center">
        <div className="inline-flex items-center justify-center p-4 bg-orange-50 dark:bg-orange-900/20 rounded-full mb-4">
          <PieChart className="text-orange-500" size={32} />
        </div>
        <h2 className="text-xl font-bold mb-2">
          {tabs.find(t => t.id === activeTab)?.label}
        </h2>
        <p className="text-slate-600 dark:text-slate-400 max-w-md mx-auto">
          The {tabs.find(t => t.id === activeTab)?.label} monitoring stream is being established with Snowflake account usage schemas.
        </p>
      </div>
    </div>
  );
};

export default Monitoring;

