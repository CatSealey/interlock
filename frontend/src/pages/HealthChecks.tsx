import React, { useState, useMemo, useEffect } from 'react';
import { Activity, Shield, Clock, Zap, Globe, HardDrive, BarChart3 } from 'lucide-react';
import { useSettings } from '../hooks/useSettings';

const HealthChecks: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>('dormancy');

  const tabs = useMemo(() => {
    const allTabs = [
      { id: 'dormancy', label: 'Dormancy Sweeper', icon: <Clock size={18} className="text-primary-600" />, streamlitName: '😴 Dormancy Sweeper' },
      { id: 'privilege', label: 'Privilege Footprint', icon: <Shield size={18} className="text-primary-600" />, streamlitName: '👑 Privilege Footprint' },
      { id: 'future-grants', label: 'Future Grants', icon: <Zap size={18} className="text-primary-600" />, streamlitName: '🔮 Future Grants' },
      { id: 'network', label: 'Network Perimeter', icon: <Globe size={18} className="text-primary-600" />, streamlitName: '🌐 Network Perimeter' },
      { id: 'resource', label: 'Resource Auditor', icon: <HardDrive size={18} className="text-primary-600" />, streamlitName: '💾 Resource Auditor' },
      { id: 'dashboard', label: 'Health Dashboard', icon: <BarChart3 size={18} className="text-primary-600" />, streamlitName: '📊 Health Dashboard' },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings['4_Health_Checks'];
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
          <Activity className="text-primary-600" size={32} />
          Health Checks
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Automated scans for account hygiene, dormant roles, and security privilege footprint.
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
        <div className="inline-flex items-center justify-center p-4 bg-rose-50 dark:bg-rose-900/20 rounded-full mb-4">
          <Activity className="text-rose-500" size={32} />
        </div>
        <h2 className="text-xl font-bold mb-2">
          {tabs.find(t => t.id === activeTab)?.label}
        </h2>
        <p className="text-slate-600 dark:text-slate-400 max-w-md mx-auto">
          The {tabs.find(t => t.id === activeTab)?.label} module is currently being optimized for the unified security model.
        </p>
      </div>
    </div>
  );
};

export default HealthChecks;

