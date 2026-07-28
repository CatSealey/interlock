import React, { useState, useMemo, useEffect } from "react";
import {
  BookOpen,
  Book,
  Search,
  Info,
  ShieldCheck,
  Lock,
  FileText,
  Activity,
  ChevronRight,
  Key,
  Clock,
  Database,
} from "lucide-react";
import { useSettings } from "../hooks/useSettings";

const KnowledgeBase: React.FC = () => {
  const { data: settings } = useSettings();
  const [activeTab, setActiveTab] = useState<string>("browse");

  const tabs = useMemo(() => {
    const allTabs = [
      {
        id: "browse",
        label: "Browse Documentation",
        icon: <Book size={18} className="text-primary-600" />,
        streamlitName: "Browse Documentation",
      },
      {
        id: "search",
        label: "Search",
        icon: <Search size={18} className="text-primary-600" />,
        streamlitName: "Search",
      },
      {
        id: "info",
        label: "Information",
        icon: <Info size={18} className="text-primary-600" />,
        streamlitName: "Information",
      },
    ];

    if (!settings) return allTabs;
    const pageSettings = settings["12_Knowledge_Base"];
    if (!pageSettings?.tabs) return allTabs;

    return allTabs.filter(
      (tab) => pageSettings.tabs[tab.streamlitName] !== false,
    );
  }, [settings]);

  useEffect(() => {
    if (tabs.length > 0 && !tabs.find((t) => t.id === activeTab)) {
      setActiveTab(tabs[0].id);
    }
  }, [tabs, activeTab]);

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2 flex items-center gap-3">
          <BookOpen className="text-primary-600" size={32} />
          Knowledge Base
        </h1>
        <p className="text-slate-600 dark:text-slate-400">
          Documentation, best practices, and search utility for all InterLock
          features.
        </p>
      </div>

      <div className="flex border-b border-gray-200 dark:border-gray-700 mb-8 font-medium overflow-x-auto scrollbar-hide">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-2 px-6 py-4 text-sm whitespace-nowrap border-b-2 transition-all duration-200 ${
              activeTab === tab.id
                ? "border-primary-600 text-primary-600"
                : "border-transparent text-gray-400 hover:text-gray-600 hover:border-gray-300"
            }`}
          >
            {tab.icon}
            {tab.label}
          </button>
        ))}
      </div>

      <div className="space-y-8">
        {activeTab === "browse" && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {[
                {
                  title: "RBAC Governance Guide",
                  category: "Guides",
                  size: "1.2 MB",
                  icon: <ShieldCheck size={20} />,
                },
                {
                  title: "RLS Best Practices",
                  category: "Standards",
                  size: "850 KB",
                  icon: <Lock size={20} />,
                },
                {
                  title: "SoD Mapping Matrix",
                  category: "Compliance",
                  size: "2.4 MB",
                  icon: <FileText size={20} />,
                },
                {
                  title: "Platform Onboarding",
                  category: "Setup",
                  size: "1.1 MB",
                  icon: <Book size={20} />,
                },
                {
                  title: "API Security Protocol",
                  category: "Technical",
                  size: "3.2 MB",
                  icon: <Key size={20} />,
                },
                {
                  title: "Disaster Recovery Plan",
                  category: "Operations",
                  size: "1.5 MB",
                  icon: <Activity size={20} />,
                },
              ].map((doc, i) => (
                <div
                  key={i}
                  className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 hover:border-primary-500/50 transition-all cursor-pointer group"
                >
                  <div className="flex justify-between items-start mb-4">
                    <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                      {doc.icon}
                    </div>
                    <span className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                      {doc.size}
                    </span>
                  </div>
                  <h4 className="font-bold text-lg dark:text-white mb-1 group-hover:text-primary-600 transition-colors">
                    {doc.title}
                  </h4>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mb-4">
                    {doc.category}
                  </p>
                  <div className="flex items-center gap-1 text-primary-600 text-xs font-bold opacity-0 group-hover:opacity-100 transition-opacity">
                    View Document <ChevronRight size={14} />
                  </div>
                </div>
              ))}
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-xl font-bold dark:text-white">
                  Document Preview
                </h3>
                <button className="px-4 py-2 bg-primary-600 text-white text-xs font-bold rounded-lg shadow-lg shadow-primary-500/20">
                  Download PDF
                </button>
              </div>
              <div className="p-8 bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-200 dark:border-gray-700 min-h-[400px]">
                <div className="max-w-3xl prose dark:prose-invert">
                  <h2 className="text-2xl font-bold mb-4">
                    RBAC Governance Guide
                  </h2>
                  <p className="text-gray-600 dark:text-gray-400 leading-relaxed mb-6">
                    This document outlines the standard operating procedures for
                    Role-Based Access Control (RBAC) within the Snowflake Data
                    Cloud using the InterLock framework.
                  </p>
                  <h3 className="text-lg font-bold mb-3">
                    1. Hierarchy Standards
                  </h3>
                  <div className="bg-white dark:bg-gray-800 p-4 rounded-xl border border-gray-200 dark:border-gray-700 mb-6 border-l-4 border-l-primary-500">
                    <p className="text-sm font-mono">
                      FR_[FUNCTIONAL_AREA]_[LEVEL]
                    </p>
                    <p className="text-sm font-mono">
                      AR_[ACCESS_TYPE]_[SCHEMA]_[PERMISSION]
                    </p>
                  </div>
                  <p className="text-sm text-gray-500 italic">
                    Select a document from the list above to view full contents.
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "search" && (
          <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
            <div className="max-w-2xl space-y-8">
              <div className="relative">
                <Search
                  className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400"
                  size={20}
                />
                <input
                  type="text"
                  placeholder="Search documentation, wikis, and guides..."
                  className="w-full pl-12 pr-4 py-4 bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-2xl outline-none focus:ring-4 focus:ring-primary-500/10 focus:border-primary-500 transition-all dark:text-white text-lg"
                />
              </div>
              <div className="space-y-4">
                <h4 className="text-xs font-bold text-gray-400 uppercase tracking-widest px-1">
                  Frequent Searches
                </h4>
                <div className="flex flex-wrap gap-2">
                  {[
                    "MFA Enforcement",
                    "Role Inheritance",
                    "RLS Templates",
                    "Audit Logs",
                    "SCIM Setup",
                  ].map((tag) => (
                    <button
                      key={tag}
                      className="px-4 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-100 dark:border-gray-700 rounded-xl text-sm font-medium text-gray-600 dark:text-gray-400 hover:border-primary-500 hover:text-primary-600 transition-all"
                    >
                      {tag}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "info" && (
          <div className="space-y-8">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {[
                {
                  label: "Total Documents",
                  value: "84",
                  icon: <FileText className="text-blue-600" />,
                },
                {
                  label: "Storage Size",
                  value: "142.5 MB",
                  icon: <Database className="text-emerald-600" />,
                },
                {
                  label: "Last Updated",
                  value: "2h ago",
                  icon: <Clock className="text-amber-600" />,
                },
              ].map((stat, i) => (
                <div
                  key={i}
                  className="bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700 flex items-center gap-4"
                >
                  <div className="p-3 bg-gray-50 dark:bg-gray-900 rounded-xl">
                    {stat.icon}
                  </div>
                  <div>
                    <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">
                      {stat.label}
                    </p>
                    <p className="text-xl font-black dark:text-white">
                      {stat.value}
                    </p>
                  </div>
                </div>
              ))}
            </div>

            <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-sm border border-gray-100 dark:border-gray-700">
              <div className="flex items-center gap-3 mb-8">
                <div className="p-2 bg-primary-50 dark:bg-primary-900/30 rounded-lg text-primary-600">
                  <Info size={24} />
                </div>
                <h3 className="text-xl font-bold dark:text-white">
                  Knowledge Base Health
                </h3>
              </div>
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
                <div className="space-y-6">
                  <p className="text-sm text-gray-500 font-medium">
                    Distribution of documentation categories across the
                    platform.
                  </p>
                  <div className="space-y-4">
                    {[
                      {
                        label: "Governance Policies",
                        color: "bg-blue-500",
                        pct: 65,
                      },
                      {
                        label: "Technical Guides",
                        color: "bg-emerald-500",
                        pct: 42,
                      },
                      {
                        label: "Compliance Reports",
                        color: "bg-amber-500",
                        pct: 88,
                      },
                    ].map((bar, i) => (
                      <div key={i} className="space-y-2">
                        <div className="flex justify-between text-xs font-bold uppercase tracking-tighter">
                          <span className="text-gray-400">{bar.label}</span>
                          <span className="dark:text-white">
                            {bar.pct}% Coverage
                          </span>
                        </div>
                        <div className="h-2 bg-gray-100 dark:bg-gray-700 rounded-full overflow-hidden">
                          <div
                            className={`h-full ${bar.color} transition-all duration-1000`}
                            style={{ width: `${bar.pct}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
                <div className="space-y-6">
                  <h4 className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">
                    Documentation Structure
                  </h4>
                  <div className="p-6 bg-slate-50 dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800 font-mono text-[10px] text-gray-500 leading-relaxed">
                    <p>src/domain/documentation/</p>
                    <p>
                      ├── guides/
                      &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;←
                      Feature guides
                    </p>
                    <p>
                      ├── compliance/
                      &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;← Security
                      & Risk
                    </p>
                    <p>
                      └── policies/
                      &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;←
                      Governance policies
                    </p>
                  </div>
                  <div className="flex gap-4">
                    <button className="flex-1 py-3 bg-primary-600 text-white font-bold rounded-xl shadow-lg shadow-primary-500/20 hover:bg-primary-700 transition-all">
                      Export Index
                    </button>
                    <button className="flex-1 py-3 border border-gray-200 dark:border-gray-700 font-bold dark:text-gray-300 rounded-xl hover:bg-gray-50 dark:hover:bg-gray-700 transition-all">
                      Submit Feedback
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default KnowledgeBase;
