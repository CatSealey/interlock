import React, { useState, useMemo, useEffect } from 'react';
import { FileText, BookOpen, Building, Search, Book, PenTool, Lock, CheckCircle, GraduationCap, ClipboardList } from 'lucide-react';
import { useSettings } from '../hooks/useSettings';

const Templates: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>('library');

  const tabs = useMemo(() => {
    const allTabs = [
      { id: 'library', label: 'Template Library', icon: <BookOpen size={18} className="text-primary-600" />, streamlitName: '📖 Template Library' },
      { id: 'sector', label: 'Sector Guidance', icon: <Building size={18} className="text-primary-600" />, streamlitName: '🏢 Sector Guidance' },
      { id: 'review', label: 'Access Review', icon: <Search size={18} className="text-primary-600" />, streamlitName: '🔍 Access Review' },
      { id: 'register', label: 'Role Register', icon: <Book size={18} className="text-primary-600" />, streamlitName: '📖 Role Register' },
      { id: 'requests', label: 'Change Requests', icon: <PenTool size={18} className="text-primary-600" />, streamlitName: '📝 Change Requests' },
      { id: 'approvals', label: 'Bespoke Approvals', icon: <Lock size={18} className="text-primary-600" />, streamlitName: '🔐 Bespoke Approvals' },
      { id: 'compliance', label: 'Compliance Docs', icon: <CheckCircle size={18} className="text-primary-600" />, streamlitName: '✅ Compliance Docs' },
      { id: 'best-practices', label: 'Best Practices', icon: <GraduationCap size={18} className="text-primary-600" />, streamlitName: '📚 Best Practices' },
      { id: 'training', label: 'Training', icon: <GraduationCap size={18} className="text-primary-600" />, streamlitName: '🎓 Training' },
      { id: 'audit', label: 'Audit Trail', icon: <ClipboardList size={18} className="text-primary-600" />, streamlitName: '📋 Audit Trail' },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings['11_Governance_Templates'];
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
          <FileText className="text-primary-600" size={32} />
          Governance Templates
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Pre-defined security blueprints and sector-specific guidance library.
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
        <div className="inline-flex items-center justify-center p-4 bg-pink-50 dark:bg-pink-900/20 rounded-full mb-4">
          <FileText className="text-pink-500" size={32} />
        </div>
        <h2 className="text-xl font-bold mb-2">
          {tabs.find(t => t.id === activeTab)?.label}
        </h2>
        <p className="text-slate-600 dark:text-slate-400 max-w-md mx-auto">
          The {tabs.find(t => t.id === activeTab)?.label} library is being populated with industry-standard governance blueprints.
        </p>
      </div>
    </div>
  );
};

export default Templates;

