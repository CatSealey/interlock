import React, { useState, useMemo, useEffect } from 'react';
import { BookOpen, Book, Search, Info } from 'lucide-react';
import { useSettings } from '../hooks/useSettings';

const KnowledgeBase: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>('browse');

  const tabs = useMemo(() => {
    const allTabs = [
      { id: 'browse', label: 'Browse Documentation', icon: <Book size={18} />, streamlitName: '📖 Browse Documentation' },
      { id: 'search', label: 'Search', icon: <Search size={18} />, streamlitName: '🔍 Search' },
      { id: 'info', label: 'Information', icon: <Info size={18} />, streamlitName: 'ℹ️ Information' },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings['12_Knowledge_Base'];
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
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-2 flex items-center gap-3">
          <BookOpen className="text-sky-500" size={32} />
          Knowledge Base
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Documentation, best practices, and search utility for all InterLock features.
        </p>
      </div>

      <div className="card mb-6">
        <div className="flex border-b border-slate-200 dark:border-slate-700 overflow-x-auto">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-2 px-6 py-3 font-medium border-b-2 transition-colors whitespace-nowrap ${activeTab === tab.id
                ? 'border-primary-600 text-primary-600 dark:text-primary-400'
                : 'border-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-300'
                }`}
            >
              {tab.icon}
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      <div className="card p-12 text-center">
        <div className="inline-flex items-center justify-center p-4 bg-sky-50 dark:bg-sky-900/20 rounded-full mb-4">
          <BookOpen className="text-sky-500" size={32} />
        </div>
        <h2 className="text-xl font-bold mb-2">
          {tabs.find(t => t.id === activeTab)?.label}
        </h2>
        <p className="text-slate-600 dark:text-slate-400 max-w-md mx-auto">
          The {tabs.find(t => t.id === activeTab)?.label} section is being indexed for high-performance searching.
        </p>
      </div>
    </div>
  );
};

export default KnowledgeBase;

